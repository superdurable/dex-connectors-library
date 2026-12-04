// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.apifox;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class ProjectSummaryQuery
        implements Query<GetProjectAPISummaryInput, GetProjectAPISummaryOutput> {
    private final ApifoxClient client;
    private final QueryDefinition definition;

    ProjectSummaryQuery(ApifoxClient client) {
        this.client = client;
        definition = ApifoxClient.definition("getProjectAPISummary", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GetProjectAPISummaryOutput> invoke(
            Call call, GetProjectAPISummaryInput input) throws InterruptedException {
        if (input == null || !input.projectID.matches("[1-9][0-9]{0,19}"))
            return failed("defect", FailureKind.VALIDATION, "Invalid Apifox project ID");
        String token;
        try {
            token = client.accessToken(call);
        } catch (ApifoxClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "Apifox access token unavailable");
        }
        try (ProviderHttpResponse response = client.export(input.projectID, token)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status != 200)
                return failed(
                        "providerRejected",
                        status == 403
                                ? FailureKind.AUTHORIZATION
                                : status == 401
                                        ? FailureKind.AUTHENTICATION
                                        : FailureKind.PROVIDER_REJECTION,
                        "Apifox rejected the lookup");
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Response exceeded configured limit");
            }
            try {
                JsonNode wire =
                        ApifoxClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                return QueryAttempt.branch("found", summary(wire, token), Receipt.empty(), null);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<GetProjectAPISummaryOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GetProjectAPISummaryOutput("", "", 0),
                Receipt.empty(),
                new Failure(kind, "apifox", "getProjectAPISummary", message));
    }

    private QueryAttempt<GetProjectAPISummaryOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "apifox", "getProjectAPISummary", "Apifox request failed"),
                delay);
    }

    private static GetProjectAPISummaryOutput summary(JsonNode wire, String token) {
        if (wire == null || !wire.isObject() || !text(wire, "openapi").startsWith("3.1"))
            throw new IllegalArgumentException();
        JsonNode info = field(wire, "info");
        JsonNode paths = field(wire, "paths");
        if (!info.isObject() || !paths.isObject()) throw new IllegalArgumentException();
        String title = text(info, "title"), version = text(info, "version");
        String label = title + version;
        if (title.isEmpty()
                || title.getBytes(StandardCharsets.UTF_8).length > 256
                || version.isEmpty()
                || version.getBytes(StandardCharsets.UTF_8).length > 64
                || label.indexOf('\r') >= 0
                || label.indexOf('\n') >= 0
                || label.indexOf(0) >= 0
                || label.contains(token)) throw new IllegalArgumentException();
        int count = 0;
        for (JsonNode methods : paths) {
            if (methods.isNull()) continue;
            if (!methods.isObject()) throw new IllegalArgumentException();
            Iterator<String> names = methods.fieldNames();
            while (names.hasNext()) {
                switch (names.next().toLowerCase(Locale.ROOT)) {
                    case "get":
                    case "post":
                    case "put":
                    case "patch":
                    case "delete":
                    case "head":
                    case "options":
                    case "trace":
                        count++;
                        break;
                    default:
                        break;
                }
            }
        }
        return new GetProjectAPISummaryOutput(title, version, count);
    }

    private static JsonNode field(JsonNode wire, String key) {
        JsonNode result = com.fasterxml.jackson.databind.node.MissingNode.getInstance();
        if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
        Iterator<Map.Entry<String, JsonNode>> fields = wire.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> entry = fields.next();
            if (entry.getKey().equalsIgnoreCase(key)) result = entry.getValue();
        }
        return result;
    }

    private static String text(JsonNode wire, String key) {
        JsonNode value = field(wire, key);
        if (value.isMissingNode() || value.isNull()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException();
        return value.textValue();
    }
}
