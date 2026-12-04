// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.suxin;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.Objects;

final class ListOrganizationsQuery
        implements Query<ListOrganizationsInput, ListOrganizationsOutput> {
    private static final QueryDefinition DEFINITION =
            SuxinClient.definition("listOrganizations", QueryDefinition.class);
    private static final ListOrganizationsOutput EMPTY =
            new ListOrganizationsOutput(Collections.emptyList());
    private final SuxinClient client;

    ListOrganizationsQuery(SuxinClient client) {
        this.client = Objects.requireNonNull(client);
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<ListOrganizationsOutput> invoke(Call call, ListOrganizationsInput input)
            throws InterruptedException {
        SuxinClient.Credentials credentials = client.resolve(call);
        if (credentials == null
                || !SuxinClient.validCredential(credentials.appId.reveal())
                || !SuxinClient.validCredential(credentials.apiKey.reveal()))
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid connection credentials");
        try {
            byte[] authorization =
                    SuxinClient.JSON.writeValueAsBytes(
                            SuxinClient.JSON
                                    .createObjectNode()
                                    .put("appId", credentials.appId.reveal())
                                    .put("apiKey", credentials.apiKey.reveal()));
            ProviderHttpRequest tokenRequest =
                    ProviderHttpRequest.newBuilder(
                                    "POST", SuxinClient.ORIGIN + "/api/v1/auth/token")
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/json")
                            .body(authorization)
                            .build();
            AuthorizationEnvelope auth;
            try (ProviderHttpResponse response = client.send(tokenRequest)) {
                QueryAttempt<ListOrganizationsOutput> failure = httpRetry(response);
                if (failure != null) return failure;
                byte[] body = response.readBoundedBody(client.byteLimit());
                if (response.getStatusCode() != 200) return rejected(response);
                auth = read(body, AuthorizationEnvelope.class);
                if (auth == null || auth.success == null) return invalid();
                if (!auth.success) return providerFailure(auth.code);
                if (auth.data == null
                        || !SuxinClient.validCredential(auth.data.accessToken)
                        || !validID(auth.data.userId)) return invalid();
            }
            ProviderHttpRequest lookup =
                    ProviderHttpRequest.newBuilder(
                                    "GET",
                                    SuxinClient.ORIGIN
                                            + "/api/v1/org/list?userId="
                                            + auth.data.userId)
                            .header("Accept", "application/json")
                            .header("Authorization", "Bearer " + auth.data.accessToken)
                            .build();
            try (ProviderHttpResponse response = client.send(lookup)) {
                QueryAttempt<ListOrganizationsOutput> failure = httpRetry(response);
                if (failure != null) return failure;
                byte[] body = response.readBoundedBody(client.byteLimit());
                if (response.getStatusCode() != 200) return rejected(response);
                OrganizationEnvelope list = read(body, OrganizationEnvelope.class);
                if (list == null || list.success == null) return invalid();
                if (!list.success) return providerFailure(list.code);
                if (list.data == null) return invalid();
                List<OrganizationSummary> organizations = new ArrayList<>(list.data.length);
                for (ProviderOrganization org : list.data) {
                    if (org == null
                            || !validID(org.orgId)
                            || org.name == null
                            || org.name.isEmpty()
                            || org.name.getBytes(StandardCharsets.UTF_8).length > 512
                            || !("COMPANY".equals(org.entityType)
                                    || "SELF_EMPLOYED".equals(org.entityType))
                            || !("VERIFIED".equals(org.certifyStatus)
                                    || "UNVERIFIED".equals(org.certifyStatus))) return invalid();
                    organizations.add(
                            new OrganizationSummary(
                                    org.orgId, org.name, org.entityType, org.certifyStatus));
                }
                return QueryAttempt.branch(
                        "listed", new ListOrganizationsOutput(organizations), Receipt.empty());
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

    private static <T> T read(byte[] body, Class<T> type) throws IOException {
        return SuxinClient.JSON.readValue(new String(body, StandardCharsets.UTF_8), type);
    }

    private static boolean validID(String value) {
        return value != null
                && !value.isEmpty()
                && value.length() <= 256
                && value.chars().allMatch(c -> c >= '0' && c <= '9');
    }

    private static QueryAttempt<ListOrganizationsOutput> httpRetry(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        if (status != 429 && status != 408 && status < 500) return null;
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        return retry(status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY, delay);
    }

    private static QueryAttempt<ListOrganizationsOutput> rejected(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        return failed(
                "providerRejected",
                status == 401 || status == 403
                        ? FailureKind.AUTHENTICATION
                        : FailureKind.PROVIDER_REJECTION,
                "Suxin rejected the request");
    }

    private static QueryAttempt<ListOrganizationsOutput> providerFailure(JsonNode code) {
        String value = code == null ? "" : code.asText();
        if ("5000".equals(value)) return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        return failed(
                "providerRejected",
                "4010".equals(value) ? FailureKind.AUTHENTICATION : FailureKind.PROVIDER_REJECTION,
                "Suxin rejected the request");
    }

    private static QueryAttempt<ListOrganizationsOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
    }

    private static QueryAttempt<ListOrganizationsOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "suxin", "listOrganizations", "Provider temporarily unavailable"),
                delay);
    }

    private static QueryAttempt<ListOrganizationsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "suxin", "listOrganizations", message));
    }

    private static class Envelope {
        public Boolean success;
        public JsonNode code;
    }

    private static final class AuthorizationEnvelope extends Envelope {
        public Token data;
    }

    private static final class OrganizationEnvelope extends Envelope {
        public ProviderOrganization[] data;
    }

    private static final class Token {
        public String accessToken;
        public String userId;
    }

    private static final class ProviderOrganization {
        public String orgId;
        public String name;
        public String entityType;
        public String certifyStatus;
    }
}
