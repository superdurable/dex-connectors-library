// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class UpdateTaskOperation implements Mutation<UpdateTaskInput, UpdateTaskOutput> {
    private final AsanaClient client;
    private final MutationDefinition definition;

    UpdateTaskOperation(AsanaClient client) {
        this.client = client;
        definition = AsanaClient.definition("updateTask", MutationDefinition.class);
        definition.validate();
    }

    public MutationDefinition definition() {
        return definition;
    }

    public String idempotencyKey(CallId id, UpdateTaskInput input) {
        return id.value();
    }

    public MutationAttempt<UpdateTaskOutput> invoke(Call call, UpdateTaskInput input)
            throws InterruptedException {
        String id = input == null ? "" : AsanaQueries.trim(input.taskId);
        UpdateTaskOutput partial = new UpdateTaskOutput(id, null, false);
        ObjectNode fields;
        try {
            fields = updateFields(input, id);
        } catch (IllegalArgumentException | DateTimeException invalid) {
            return failed(
                    "defect",
                    FailureKind.VALIDATION,
                    "Invalid Asana task update",
                    partial,
                    Receipt.empty());
        }
        long deadlineNanos = System.nanoTime() + Duration.ofSeconds(25).toNanos();
        SecretString token;
        try {
            token = client.resolveToken(call);
        } catch (IOException | RuntimeException error) {
            if (!TaskQuery.terminalCredential(error))
                return retry(FailureKind.AVAILABILITY, Duration.ZERO);
            return failed(
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "Asana credential is unavailable",
                    partial,
                    Receipt.empty());
        }
        if (token == null
                || token.reveal().isEmpty()
                || !ProviderHttp.isHeaderSafeCredential(token.reveal()))
            return failed(
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "Asana credential is unavailable or unsafe",
                    partial,
                    Receipt.empty());
        Receipt receipt =
                new Receipt(
                        call.getId(),
                        "asana",
                        Rfc3339NanoTimestamp.now(),
                        call.getIdempotencyKey(),
                        id,
                        "",
                        null);
        String section = AsanaQueries.trim(input.sectionId);
        if (!section.isEmpty()) {
            ObjectNode body = AsanaClient.JSON.createObjectNode();
            body.putObject("data").put("task", id);
            Reply move =
                    exchange(
                            "POST",
                            "/sections/" + section + "/addTask",
                            body,
                            token,
                            partial,
                            receipt,
                            deadlineNanos);
            if (move.decision != null) return move.decision;
            partial = new UpdateTaskOutput(id, null, true);
        }
        boolean readBack = fields.size() == 0;
        ObjectNode body = AsanaClient.JSON.createObjectNode();
        body.set("data", fields);
        Reply reply =
                exchange(
                        readBack ? "GET" : "PUT",
                        AsanaQueries.detailPath(id),
                        readBack ? null : body,
                        token,
                        partial,
                        receipt,
                        deadlineNanos);
        if (reply.decision != null) return reply.decision;
        try {
            Task task = AsanaQueries.taskDetail(AsanaClient.JSON.readTree(reply.body));
            if (readBack || id.equals(task.id))
                return MutationAttempt.branch(
                        "updated",
                        new UpdateTaskOutput(id, task, partial.isMovedToSection),
                        receipt);
        } catch (IOException | IllegalArgumentException | DateTimeException invalid) {
            return retry(FailureKind.PROTOCOL, Duration.ZERO);
        }
        return retry(FailureKind.PROTOCOL, Duration.ZERO);
    }

    private Reply exchange(
            String method,
            String path,
            JsonNode payload,
            SecretString token,
            UpdateTaskOutput output,
            Receipt receipt,
            long deadlineNanos)
            throws InterruptedException {
        long remainingNanos = deadlineNanos - System.nanoTime();
        if (remainingNanos <= 0) return new Reply(retry(FailureKind.TRANSPORT, Duration.ZERO));
        try (ProviderHttpResponse response =
                client.send(method, path, token, payload, Duration.ofNanos(remainingNanos))) {
            int status = response.getStatusCode();
            boolean success = status >= 200 && status < 300;
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return new Reply(retry(FailureKind.RATE_LIMIT, delay));
            if (success) {
                String value;
                try {
                    value =
                            new String(
                                    response.readBoundedBody(client.byteLimit()),
                                    StandardCharsets.UTF_8);
                } catch (BodyTooLargeException oversized) {
                    return new Reply(retry(FailureKind.RESPONSE_TOO_LARGE, Duration.ZERO));
                }
                if (value.contains(token.reveal()))
                    return new Reply(retry(FailureKind.PROTOCOL, Duration.ZERO));
                return new Reply(value);
            }
            boolean readBack = method.equals("GET");
            if (!readBack) {
                try {
                    response.readBoundedBody(ProviderHttp.MAX_ERROR_BODY_BYTES);
                } catch (IOException unreadable) {
                    return new Reply(retry(FailureKind.AVAILABILITY, delay));
                }
            }
            if (status == 404)
                return new Reply(
                        failed(
                                "notFound",
                                FailureKind.NOT_FOUND,
                                "Asana task or section is missing or inaccessible",
                                output,
                                receipt));
            if (readBack
                    ? (status >= 400 && status < 500 && status != 408)
                    : definiteRefusal(status)) {
                return new Reply(
                        failed(
                                "providerRejected",
                                TaskQuery.rejection(status),
                                "Asana rejected the task update",
                                output,
                                receipt));
            }
            if (readBack && status < 500 && status != 408)
                return new Reply(retry(FailureKind.PROTOCOL, Duration.ZERO));
            return new Reply(retry(FailureKind.AVAILABILITY, delay));
        } catch (IOException unavailable) {
            return new Reply(retry(FailureKind.TRANSPORT, Duration.ZERO));
        }
    }

    static boolean definiteRefusal(int status) {
        switch (status) {
            case 400:
            case 401:
            case 403:
            case 411:
            case 413:
            case 414:
            case 415:
            case 422:
                return true;
            default:
                return false;
        }
    }

    private static ObjectNode updateFields(UpdateTaskInput input, String id) {
        if (input == null || !AsanaQueries.gid(id) || input.customFields.size() > 20)
            throw new IllegalArgumentException();
        String section = AsanaQueries.trim(input.sectionId);
        if (!section.isEmpty() && !AsanaQueries.gid(section)) throw new IllegalArgumentException();
        ObjectNode fields = AsanaClient.JSON.createObjectNode();
        if (input.isCompleted != null) fields.put("completed", input.isCompleted);
        addTaskFields(fields, input.assigneeId, input.dueOn, input.customFields);
        if (fields.size() == 0 && section.isEmpty()) throw new IllegalArgumentException();
        return fields;
    }

    static void addTaskFields(
            ObjectNode fields,
            String assigneeId,
            String dueOn,
            List<CustomFieldValueInput> customFields) {
        if (assigneeId != null) {
            String assignee = AsanaQueries.trim(assigneeId);
            if (assignee.isEmpty()) fields.putNull("assignee");
            else {
                if (!"me".equals(assignee)
                        && !AsanaQueries.gid(assignee)
                        && !(assignee.getBytes(StandardCharsets.UTF_8).length <= 254
                                && assignee.matches("[^\\s@]+@[^\\s@]+\\.[^\\s@]+")))
                    throw new IllegalArgumentException();
                fields.put("assignee", assignee);
            }
        }
        if (dueOn != null) {
            String date = AsanaQueries.trim(dueOn);
            if (date.isEmpty()) fields.putNull("due_on");
            else {
                if (!date.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}"))
                    throw new IllegalArgumentException();
                LocalDate.parse(date);
                fields.put("due_on", date);
            }
        }
        if (customFields.size() > 20) throw new IllegalArgumentException();
        if (!customFields.isEmpty()) {
            ObjectNode custom = fields.putObject("custom_fields");
            for (CustomFieldValueInput field : customFields) {
                if (field == null) throw new IllegalArgumentException();
                String key = AsanaQueries.trim(field.customFieldId);
                if (!AsanaQueries.gid(key) || custom.has(key)) throw new IllegalArgumentException();
                setCustomField(custom, key, field);
            }
        }
    }

    private static void setCustomField(ObjectNode custom, String key, CustomFieldValueInput field) {
        String enumOption = AsanaQueries.trim(field.enumOptionId);
        int set =
                (field.text != null ? 1 : 0)
                        + (field.number != null ? 1 : 0)
                        + (enumOption.isEmpty() ? 0 : 1)
                        + (field.multiEnumOptionIds != null ? 1 : 0);
        if (set != 1) throw new IllegalArgumentException();
        if (field.text != null) {
            if (field.text.codePointCount(0, field.text.length()) > 65536
                    || field.text
                            .codePoints()
                            .anyMatch(c ->
                                    c == 127 || (c < 32 && c != '\t' && c != '\n' && c != '\r')))
                throw new IllegalArgumentException();
            custom.put(key, field.text);
        } else if (field.number != null) {
            if (!Double.isFinite(field.number)) throw new IllegalArgumentException();
            custom.put(key, field.number);
        } else if (!enumOption.isEmpty()) {
            if (!AsanaQueries.gid(enumOption)) throw new IllegalArgumentException();
            custom.put(key, enumOption);
        } else {
            if (field.multiEnumOptionIds.size() > 50) throw new IllegalArgumentException();
            ArrayNode options = custom.putArray(key);
            for (String value : field.multiEnumOptionIds) {
                if (value == null || !AsanaQueries.gid(AsanaQueries.trim(value)))
                    throw new IllegalArgumentException();
                options.add(AsanaQueries.trim(value));
            }
        }
    }

    private static MutationAttempt<UpdateTaskOutput> retry(FailureKind kind, Duration delay) {
        return MutationAttempt.retry(
                new Failure(kind, "asana", "updateTask", "Asana task update must be retried"),
                delay);
    }

    private static MutationAttempt<UpdateTaskOutput> failed(
            String branch,
            FailureKind kind,
            String message,
            UpdateTaskOutput value,
            Receipt receipt) {
        return MutationAttempt.branch(
                branch, value, receipt, new Failure(kind, "asana", "updateTask", message));
    }

    private static final class Reply {
        final String body;
        final MutationAttempt<UpdateTaskOutput> decision;

        Reply(String value) {
            body = value;
            decision = null;
        }

        Reply(MutationAttempt<UpdateTaskOutput> attempt) {
            body = null;
            decision = attempt;
        }
    }
}
