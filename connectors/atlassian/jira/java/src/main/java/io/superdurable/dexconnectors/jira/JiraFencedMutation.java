// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

abstract class JiraFencedMutation<Input, Output> implements Mutation<Input, Output> {
    static final String CALL_PROPERTY = "dex.connector.call";

    private final JiraClient client;
    private final String operation;
    private final String subject;
    private final MutationDefinition definition;

    JiraFencedMutation(JiraClient client, String operation, String subject) {
        this.client = client;
        this.operation = operation;
        this.subject = subject;
        this.definition = JiraClient.mutationDefinition(operation);
    }

    @Override public final MutationDefinition definition() {
        return definition;
    }

    @Override public final String idempotencyKey(CallId callId, Input input) {
        return callId.toString();
    }

    @Override public final MutationAttempt<Output> invoke(Call call, Input input) throws InterruptedException {
        Output requested = echo(input);
        ObjectNode body;
        try {
            body = request(input, requested);
        } catch (IllegalArgumentException invalid) {
            return MutationAttempt.branch("defect", requested, Receipt.empty(),
                    failure(FailureKind.VALIDATION, invalid.getMessage()));
        }

        Fence fence;
        try {
            fence = new Fence(call, definition.getStepDefaults().getExecuteMethodTimeout(),
                    Fence.DEFAULT_WRITE_WINDOW_FRACTION, call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return MutationAttempt.branch("defect", requested, Receipt.empty(),
                    failure(FailureKind.LOCAL_DEFECT, "Jira dispatch fence could not be constructed"));
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED) return checkpointRetry(Duration.ZERO);
        String providerId = decision.getMarker() == null ? "" : decision.getMarker().getProviderId();
        boolean hasPriorSend = decision.getMaximumPriorSends() > 0;
        boolean needsReadBack = hasPriorSend || !providerId.isEmpty() || decision.getKind() != DecisionKind.SEND_ALLOWED;

        JiraClient.Session session;
        try {
            session = client.openSession(call);
        } catch (JiraClient.ReadFailure unavailable) {
            if (!needsReadBack) {
                try {
                    fence.recordNotSent();
                } catch (CheckpointException | DispatchNotAllowedException missed) {
                    return checkpointRetry(unavailable.delay);
                }
            }
            Failure reason = failure(unavailable.kind, unavailable.getMessage());
            return unavailable.isRetry() ? MutationAttempt.retry(reason, unavailable.delay)
                    : refuse(hasPriorSend, "defect", requested, reason, Receipt.empty());
        }

        ReadBack readBack = new ReadBack(session, callMarker(call.getId().toString()));
        if (needsReadBack) {
            try {
                JsonNode resource = find(readBack, requested, providerId);
                if (resource != null) return complete(readBack, null, requested, resource);
            } catch (ReadBackUnavailable unavailable) {
                return readBackRetry();
            }
            if (!providerId.isEmpty() || decision.getKind() == DecisionKind.READ_BACK_REQUIRED) {
                return MutationAttempt.uncertain(requested,
                        failure(FailureKind.AVAILABILITY, "Jira " + subject + " dispatch may have succeeded"),
                        session.receipt(null, ""));
            }
        }
        body.putArray("properties").addObject().put("key", CALL_PROPERTY).put("value", readBack.marker);
        return dispatch(fence, readBack, requested, body, decision.getMaximumPriorSends(), call.getMaxSends());
    }

    abstract Output echo(Input input);
    abstract ObjectNode request(Input input, Output requested);
    abstract String path(Output requested);
    abstract Output rejected(Output requested, List<String> fields);
    abstract String notFoundBranch();
    abstract String acceptedId(JsonNode resource);
    abstract boolean hasCompleteIdentity(JsonNode resource);
    abstract MutationAttempt<Output> complete(ReadBack readBack, JiraClient.Exchange response, Output requested, JsonNode resource);
    abstract JsonNode find(ReadBack readBack, Output requested, String id)
            throws InterruptedException, ReadBackUnavailable;

    private MutationAttempt<Output> dispatch(Fence fence, ReadBack readBack, Output requested, ObjectNode body,
            int priorSends, int maximumSends) throws InterruptedException {
        JiraClient.Exchange response;
        boolean canResend = priorSends + 1 < maximumSends;
        try {
            byte[] payload = bytes(body);
            response = fence.dispatch(deadline -> readBack.session.write(path(requested), payload, deadline));
        } catch (CheckpointException | InsufficientAttemptTimeException unavailable) {
            return checkpointRetry(Duration.ZERO);
        } catch (DispatchNotAllowedException invalid) {
            return refuse(priorSends > 0, "defect", requested,
                    failure(FailureKind.LOCAL_DEFECT, "Jira dispatch was not allowed"), readBack.session.receipt(null, ""));
        } catch (IOException unknown) {
            return reconcile(readBack, null, requested, "",
                    failure(FailureKind.TRANSPORT, "Jira " + subject + " outcome is unknown"), canResend, true);
        }
        int status = response.status;
        if (status >= 200 && status <= 299) return accepted(fence, readBack, response, requested);
        if (status == 0 && response.isProvablyNotSent)
            return retryAfterRefusal(fence, FailureKind.TRANSPORT, "Jira could not be reached", Duration.ZERO);
        if (status == 429 || status == 503)
            return retryAfterRefusal(fence, JiraClient.statusKind(status),
                    "Jira " + subject + " is temporarily unavailable", response.retryAfter);
        if (response.bodyFailure == null && isRefusal(status)) {
            if (status == 401 && readBack.session.refreshRejected())
                return retryAfterRefusal(fence, FailureKind.AUTHENTICATION, "Jira access token was refreshed", Duration.ZERO);
            List<String> fields = status == 404 ? Collections.emptyList() : rejectedFields(response.document);
            if (priorSends == 0 && !recordCanResend(fence)) return checkpointRetry(Duration.ZERO);
            String message = "Jira rejected the " + subject + " with HTTP " + status;
            if (!fields.isEmpty()) message += " (fields: " + String.join(", ", fields) + ")";
            return refuse(priorSends > 0, status == 404 ? notFoundBranch() : "providerRejected",
                    rejected(requested, fields), failure(JiraClient.statusKind(status), message),
                    readBack.session.receipt(response, ""));
        }
        FailureKind kind = status == 0 || response.bodyFailure != null ? FailureKind.TRANSPORT : FailureKind.AVAILABILITY;
        return reconcile(readBack, response, requested, "",
                failure(kind, "Jira " + subject + " outcome is unknown"), canResend, true);
    }

    private MutationAttempt<Output> accepted(Fence fence, ReadBack readBack, JiraClient.Exchange response,
            Output requested) throws InterruptedException {
        String id = acceptedId(response.document);
        boolean hasCheckpoint = false;
        if (!id.isEmpty()) {
            try {
                fence.recordProviderId(id);
                hasCheckpoint = true;
            } catch (CheckpointException | DispatchNotAllowedException unavailable) {
                // The Jira response still proves acceptance.
            }
            if (hasCompleteIdentity(response.document)) {
                return complete(readBack, response, requested, response.document);
            }
        }
        FailureKind kind = response.bodyFailure == null ? FailureKind.PROTOCOL : response.bodyFailure;
        return reconcile(readBack, response, requested, id,
                failure(kind, "Jira accepted the " + subject + " but returned an unusable response"), false, hasCheckpoint);
    }

    private MutationAttempt<Output> reconcile(ReadBack readBack, JiraClient.Exchange response, Output requested,
            String id, Failure reason, boolean canResend, boolean canRetryRead) throws InterruptedException {
        try {
            JsonNode recovered = find(readBack, requested, id);
            if (recovered != null) return complete(readBack, response, requested, recovered);
            if (canResend) return MutationAttempt.retry(reason);
        } catch (ReadBackUnavailable unavailable) {
            if (canRetryRead) return readBackRetry();
        }
        return MutationAttempt.uncertain(requested, reason, readBack.session.receipt(response, ""));
    }

    static String identity(JsonNode resource) {
        if (resource == null) return "";
        String id = resource.path("id").textValue();
        return id != null && JiraIssueWire.NUMERIC_ID.matcher(id).matches() ? id : "";
    }

    static byte[] bytes(ObjectNode body) {
        return body.toString().getBytes(StandardCharsets.UTF_8);
    }

    private MutationAttempt<Output> retryAfterRefusal(Fence fence, FailureKind kind, String message, Duration delay) {
        return recordCanResend(fence) ? MutationAttempt.retry(failure(kind, message), delay) : checkpointRetry(delay);
    }

    private static boolean recordCanResend(Fence fence) {
        try {
            fence.recordCanResend();
            return true;
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            return false;
        }
    }

    private MutationAttempt<Output> checkpointRetry(Duration delay) {
        return MutationAttempt.retry(failure(FailureKind.AVAILABILITY, "Jira dispatch checkpoint is unavailable"), delay);
    }

    private MutationAttempt<Output> readBackRetry() {
        return MutationAttempt.retry(failure(FailureKind.AVAILABILITY, "Jira " + subject + " read-back is temporarily unavailable"));
    }

    private Failure failure(FailureKind kind, String reason) {
        return new Failure(kind, "jira", operation, reason);
    }

    private static <Value> MutationAttempt<Value> refuse(boolean hasPriorSend, String branch,
            Value requested, Failure reason, Receipt receipt) {
        return hasPriorSend ? MutationAttempt.uncertain(requested, reason, receipt)
                : MutationAttempt.branch(branch, requested, receipt, reason);
    }

    private static boolean isRefusal(int status) {
        switch (status) {
            case 400: case 401: case 403: case 404: case 411: case 413: case 414: case 415: case 422:
                return true;
            default: return false;
        }
    }

    private static List<String> rejectedFields(JsonNode body) {
        JsonNode errors = body == null ? null : body.path("errors");
        if (errors == null || !errors.isObject()) return Collections.emptyList();
        List<String> fields = new ArrayList<>();
        java.util.Iterator<java.util.Map.Entry<String, JsonNode>> entries = errors.fields();
        while (entries.hasNext()) {
            java.util.Map.Entry<String, JsonNode> entry = entries.next();
            if (!entry.getValue().isTextual() && !entry.getValue().isNull()) return Collections.emptyList();
            if (JiraIssueWire.FIELD_ID.matcher(entry.getKey()).matches()) fields.add(entry.getKey());
        }
        Collections.sort(fields);
        return fields.subList(0, Math.min(fields.size(), 20));
    }

    private static String callMarker(String callId) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(callId.getBytes(StandardCharsets.UTF_8));
            StringBuilder marker = new StringBuilder(digest.length * 2);
            for (byte value : digest) {
                marker.append(Character.forDigit(value >>> 4 & 15, 16));
                marker.append(Character.forDigit(value & 15, 16));
            }
            return marker.toString();
        } catch (NoSuchAlgorithmException missing) {
            throw new IllegalStateException("SHA-256 is unavailable", missing);
        }
    }

    static final class ReadBack {
        final JiraClient.Session session;
        private final String marker;

        ReadBack(JiraClient.Session session, String marker) {
            this.session = session;
            this.marker = marker;
        }

        JsonNode read(String method, String path, byte[] body) throws InterruptedException, ReadBackUnavailable {
            JiraClient.Exchange response = session.read(method, path, body);
            if (response.status == 0 || response.status == 408 || response.status == 429
                    || response.status >= 500 || response.bodyFailure == FailureKind.TRANSPORT)
                throw new ReadBackUnavailable();
            return response.status == 200 && response.bodyFailure == null ? response.document : null;
        }

        boolean matches(JsonNode value) {
            return value != null && value.isTextual() && marker.equalsIgnoreCase(value.textValue());
        }

        boolean hasProperty(String path) throws InterruptedException, ReadBackUnavailable {
            JsonNode result = read("GET", path, null);
            return result != null && matches(result.path("value"));
        }
    }

    static final class ReadBackUnavailable extends Exception {}
}
