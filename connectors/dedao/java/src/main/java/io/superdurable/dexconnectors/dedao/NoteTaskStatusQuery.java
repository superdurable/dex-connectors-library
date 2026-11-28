// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dedao;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class NoteTaskStatusQuery implements Query<GetNoteTaskStatusInput, GetNoteTaskStatusOutput> {
    private final DedaoClient client;
    private final QueryDefinition definition;

    NoteTaskStatusQuery(DedaoClient client) {
        this.client = client;
        definition = DedaoClient.definition("getNoteTaskStatus", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GetNoteTaskStatusOutput> invoke(Call call, GetNoteTaskStatusInput input)
            throws InterruptedException {
        if (input == null || !input.taskID.matches("[A-Za-z0-9_-]{1,128}"))
            return failed("defect", FailureKind.VALIDATION, "Invalid Get Note task ID");
        try (ProviderHttpResponse response = client.send(call, input.taskID)) {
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
                        "Dedao rejected the lookup");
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
                JsonNode wire = DedaoClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                JsonNode success = field(wire, "success");
                if (!success.isBoolean()) throw new IllegalArgumentException();
                JsonNode data = field(wire, "data");
                if (data.isMissingNode() || data.isNull())
                    data = DedaoClient.JSON.createObjectNode();
                String state = text(data, "status");
                String noteID = text(data, "note_id");
                if (!success.booleanValue())
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Get Note rejected the task request");
                if (!Arrays.asList("pending", "processing", "success", "failed").contains(state)
                        || noteID.getBytes(StandardCharsets.UTF_8).length > 128)
                    throw new IllegalArgumentException();
                GetNoteTaskStatusOutput output =
                        new GetNoteTaskStatusOutput(input.taskID, state, noteID);
                return QueryAttempt.branch("found", output, Receipt.empty(), null);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (DedaoClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<GetNoteTaskStatusOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GetNoteTaskStatusOutput("", "", ""),
                Receipt.empty(),
                new Failure(kind, "dedao", "getNoteTaskStatus", message));
    }

    private QueryAttempt<GetNoteTaskStatusOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "dedao", "getNoteTaskStatus", "Dedao request failed"), delay);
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
