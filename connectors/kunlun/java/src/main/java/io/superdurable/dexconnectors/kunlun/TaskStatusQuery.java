// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kunlun;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class TaskStatusQuery implements Query<GetTaskStatusInput, GetTaskStatusOutput> {
    private final MurekaClient client;
    private final QueryDefinition definition;

    TaskStatusQuery(MurekaClient client) {
        this.client = client;
        definition = MurekaClient.definition("getTaskStatus", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GetTaskStatusOutput> invoke(Call call, GetTaskStatusInput input)
            throws InterruptedException {
        if (input == null || !input.taskId.matches("[a-zA-Z0-9_-]{1,128}"))
            return failed("defect", FailureKind.VALIDATION, "Invalid task identifier");
        String path = "/v1/song/query/" + input.taskId;
        try (ProviderHttpResponse response = client.send(call, path)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) {
                try {
                    JsonNode error =
                            field(
                                    MurekaClient.JSON.readTree(
                                            new String(
                                                    response.readBoundedBody(client.byteLimit()),
                                                    StandardCharsets.UTF_8)),
                                    "error");
                    if (field(error, "message")
                            .asText("")
                            .toLowerCase(Locale.ROOT)
                            .contains("exceeded your current quota"))
                        return retry(FailureKind.QUOTA_EXHAUSTED, delay);
                } catch (IOException | IllegalArgumentException unavailable) {
                    // The status still identifies a rate limit when the diagnostic cannot be read.
                }
                return retry(FailureKind.RATE_LIMIT, delay);
            }
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status == 404)
                return failed("notFound", FailureKind.NOT_FOUND, "Task was not found");
            if (status != 200)
                return failed(
                        "providerRejected",
                        status == 403
                                ? FailureKind.AUTHORIZATION
                                : status == 401
                                        ? FailureKind.AUTHENTICATION
                                        : FailureKind.PROVIDER_REJECTION,
                        "Mureka rejected the lookup");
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
                        MurekaClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
                String id = text(wire, "id");
                String state = text(wire, "status");
                if (!input.taskId.equals(id)
                        || !Arrays.asList(
                                        "preparing",
                                        "queued",
                                        "running",
                                        "streaming",
                                        "reviewing",
                                        "succeeded",
                                        "failed",
                                        "timeouted",
                                        "cancelled")
                                .contains(state)) throw new IllegalArgumentException();
                GetTaskStatusOutput output =
                        new GetTaskStatusOutput(id, state, text(wire, "model"));
                return QueryAttempt.branch("found", output, Receipt.empty(), null);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (MurekaClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<GetTaskStatusOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GetTaskStatusOutput("", "", ""),
                Receipt.empty(),
                new Failure(kind, "kunlun", "getTaskStatus", message));
    }

    private QueryAttempt<GetTaskStatusOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "kunlun", "getTaskStatus", "Mureka request failed"), delay);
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
