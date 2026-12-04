// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.huaweicloud;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.Objects;

final class ListAccessibleProjectsQuery
        implements Query<ListAccessibleProjectsInput, ListAccessibleProjectsOutput> {
    private static final QueryDefinition DEFINITION =
            HuaweiCloudClient.definition("listAccessibleProjects", QueryDefinition.class);
    private static final ListAccessibleProjectsOutput EMPTY =
            new ListAccessibleProjectsOutput(Collections.emptyList());
    private final HuaweiCloudClient client;

    ListAccessibleProjectsQuery(HuaweiCloudClient client) {
        this.client = Objects.requireNonNull(client);
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<ListAccessibleProjectsOutput> invoke(
            Call call, ListAccessibleProjectsInput input) throws InterruptedException {
        HuaweiCloudClient.Credentials credentials = client.resolve(call);
        if (credentials == null
                || !HuaweiCloudClient.validCredential(credentials.accountName.reveal())
                || !HuaweiCloudClient.validCredential(credentials.iamUsername.reveal())
                || !HuaweiCloudClient.validCredential(credentials.iamPassword.reveal()))
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid connection credentials");
        try {
            com.fasterxml.jackson.databind.node.ObjectNode payload =
                    HuaweiCloudClient.JSON.createObjectNode();
            com.fasterxml.jackson.databind.node.ObjectNode auth = payload.putObject("auth");
            com.fasterxml.jackson.databind.node.ObjectNode identity = auth.putObject("identity");
            identity.putArray("methods").add("password");
            com.fasterxml.jackson.databind.node.ObjectNode user =
                    identity.putObject("password").putObject("user");
            user.putObject("domain").put("name", credentials.accountName.reveal());
            user.put("name", credentials.iamUsername.reveal())
                    .put("password", credentials.iamPassword.reveal());
            auth.putObject("scope")
                    .putObject("domain")
                    .put("name", credentials.accountName.reveal());
            ProviderHttpRequest login =
                    request("POST", "/v3/auth/tokens")
                            .body(HuaweiCloudClient.JSON.writeValueAsBytes(payload))
                            .build();
            String token;
            try (ProviderHttpResponse response = client.send(login)) {
                QueryAttempt<ListAccessibleProjectsOutput> failure = httpRetry(response);
                if (failure != null) return failure;
                response.readBoundedBody(client.byteLimit());
                if (response.getStatusCode() != 201) return rejected(response);
                token = response.getHeaders().first("X-Subject-Token");
                if (token == null
                        || token.isEmpty()
                        || token.length() >= 32768
                        || !token.chars().allMatch(c -> c > 32 && c < 127)) return invalid();
            }
            ProviderHttpRequest lookup =
                    request("GET", "/v3/auth/projects").header("X-Auth-Token", token).build();
            try (ProviderHttpResponse response = client.send(lookup)) {
                QueryAttempt<ListAccessibleProjectsOutput> failure = httpRetry(response);
                if (failure != null) return failure;
                byte[] body = response.readBoundedBody(client.byteLimit());
                if (response.getStatusCode() != 200) return rejected(response);
                ProjectEnvelope list =
                        HuaweiCloudClient.JSON.readValue(
                                new String(body, StandardCharsets.UTF_8), ProjectEnvelope.class);
                if (list == null || list.projects == null) return invalid();
                List<AccessibleProject> projects = new ArrayList<>(list.projects.length);
                for (ProviderProject project : list.projects) {
                    if (project == null
                            || project.id == null
                            || project.id.isEmpty()
                            || project.domainId == null
                            || project.domainId.isEmpty()
                            || project.enabled == null) return invalid();
                    projects.add(
                            new AccessibleProject(
                                    project.id,
                                    project.name == null ? "" : project.name,
                                    project.enabled,
                                    project.domainId));
                }
                return QueryAttempt.branch(
                        "found", new ListAccessibleProjectsOutput(projects), Receipt.empty());
            }
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Response exceeded configured limit");
        } catch (com.fasterxml.jackson.core.JsonProcessingException malformed) {
            return invalid();
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private static ProviderHttpRequest.Builder request(String method, String path) {
        return ProviderHttpRequest.newBuilder(method, HuaweiCloudClient.ORIGIN + path)
                .header("Accept", "application/json")
                .header("Content-Type", "application/json;charset=utf8");
    }

    private static QueryAttempt<ListAccessibleProjectsOutput> httpRetry(
            ProviderHttpResponse response) {
        int status = response.getStatusCode();
        if (status != 429 && status != 408 && status < 500) return null;
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        return retry(status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY, delay);
    }

    private static QueryAttempt<ListAccessibleProjectsOutput> rejected(
            ProviderHttpResponse response) {
        int status = response.getStatusCode();
        return failed(
                "providerRejected",
                status == 401
                        ? FailureKind.AUTHENTICATION
                        : status == 403
                                ? FailureKind.AUTHORIZATION
                                : FailureKind.PROVIDER_REJECTION,
                "HuaweiCloud rejected the request");
    }

    private static QueryAttempt<ListAccessibleProjectsOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
    }

    private static QueryAttempt<ListAccessibleProjectsOutput> retry(
            FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(
                        kind,
                        "huaweicloud",
                        "listAccessibleProjects",
                        "Provider temporarily unavailable"),
                delay);
    }

    private static QueryAttempt<ListAccessibleProjectsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "huaweicloud", "listAccessibleProjects", message));
    }

    private static final class ProjectEnvelope {
        public ProviderProject[] projects;
    }

    private static final class ProviderProject {
        public String id;
        public String name;
        public Boolean enabled;

        @com.fasterxml.jackson.annotation.JsonProperty("domain_id")
        public String domainId;
    }
}
