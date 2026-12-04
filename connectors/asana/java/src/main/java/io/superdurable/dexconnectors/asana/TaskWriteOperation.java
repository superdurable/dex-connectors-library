// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;

abstract class TaskWriteOperation<I, O> implements Mutation<I, O> {
    private final AsanaClient client;
    private final MutationDefinition definition;
    private final String operation, success, notFound, collection, query;

    TaskWriteOperation(
            AsanaClient client,
            String operation,
            String success,
            String notFound,
            String collection,
            String fields) {
        this.client = client;
        this.operation = operation;
        this.success = success;
        this.notFound = notFound;
        this.collection = collection;
        this.query = "?opt_fields=" + ProviderHttp.encodeFormComponent(fields);
        this.definition = AsanaClient.definition(operation, MutationDefinition.class);
        definition.validate();
    }

    abstract O echo(I input);

    abstract String postPath(I input);

    abstract ObjectNode fields(I input, O echo);

    abstract O decode(JsonNode row, String id, O echo);

    public MutationDefinition definition() {
        return definition;
    }

    public String idempotencyKey(CallId id, I input) {
        return id.value();
    }

    public MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
        O echo = echo(input);
        ObjectNode body = AsanaClient.JSON.createObjectNode();
        String path;
        try {
            if (input == null) throw new IllegalArgumentException();
            body.set("data", fields(input, echo));
            path = postPath(input) + query;
        } catch (IllegalArgumentException | DateTimeException invalid) {
            return failed("defect", echo, Receipt.empty(), FailureKind.VALIDATION);
        }
        long deadline = System.nanoTime() + Duration.ofSeconds(25).toNanos();
        Fence fence;
        try {
            fence =
                    Fence.requiringDispatchCheckpoint(
                            call,
                            definition.getStepDefaults().getExecuteMethodTimeout(),
                            call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return failed("defect", echo, Receipt.empty(), FailureKind.LOCAL_DEFECT);
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED)
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        String saved = decision.getMarker() == null ? "" : decision.getMarker().getProviderId();
        int prior = decision.getMaximumPriorSends();
        Receipt receipt = receipt(call, "");
        if (!saved.isEmpty() && !AsanaQueries.gid(saved))
            return uncertain(echo, receipt, FailureKind.PROTOCOL);
        if (saved.isEmpty() && decision.getKind() == DecisionKind.READ_BACK_REQUIRED)
            return uncertain(echo, receipt, FailureKind.TRANSPORT);
        SecretString token;
        try {
            token = client.resolveToken(call);
        } catch (IOException | RuntimeException invalid) {
            return credentialFailure(fence, decision, echo, TaskQuery.terminalCredential(invalid));
        }
        if (token == null
                || token.reveal().isEmpty()
                || !ProviderHttp.isHeaderSafeCredential(token.reveal()))
            return credentialFailure(fence, decision, echo, true);
        Duration remaining = Duration.ofNanos(deadline - System.nanoTime());
        if (remaining.compareTo(Duration.ofMillis(2500)) < 0) {
            if (saved.isEmpty() && decision.getKind() == DecisionKind.SEND_ALLOWED) {
                try {
                    fence.recordNotSent();
                } catch (CheckpointException | DispatchNotAllowedException lost) {
                    return retry(FailureKind.AVAILABILITY, Duration.ZERO);
                }
            }
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
        if (!saved.isEmpty()) return readBack(call, echo, saved, token, remaining);

        Response response;
        try {
            response =
                    fence.dispatch(writeDeadline -> {
                        Duration budget = Duration.ofNanos(deadline - System.nanoTime());
                        Duration window = Duration.between(Instant.now(), writeDeadline);
                        return exchange(
                                "POST",
                                path,
                                token,
                                body,
                                budget.compareTo(window) < 0 ? budget : window);
                    });
        } catch (CheckpointException | InsufficientAttemptTimeException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        } catch (DispatchNotAllowedException forbidden) {
            return prior > 0
                    ? uncertain(echo, Receipt.empty(), FailureKind.LOCAL_DEFECT)
                    : failed("defect", echo, Receipt.empty(), FailureKind.LOCAL_DEFECT);
        } catch (IOException | AddressRefusalException error) {
            if (error instanceof AddressRefusalException
                    || error instanceof ProviderTransportException
                            && ((ProviderTransportException) error).isProvablyNotSent())
                return canResend(fence, FailureKind.TRANSPORT, Duration.ZERO);
            return unknown(call, prior, echo, receipt, FailureKind.TRANSPORT);
        }
        int status = response.status;
        if (status >= 200 && status < 300) return accepted(call, echo, fence, response, receipt);
        if (status == 429 || status == 503)
            return canResend(
                    fence,
                    status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                    response.delay);
        if (response.bodyFailure == null
                && (status == 404 || UpdateTaskOperation.definiteRefusal(status))) {
            FailureKind kind = status == 404 ? FailureKind.NOT_FOUND : TaskQuery.rejection(status);
            if (prior > 0) return uncertain(echo, receipt, kind);
            try {
                fence.recordCanResend();
            } catch (CheckpointException | DispatchNotAllowedException lost) {
                return retry(FailureKind.AVAILABILITY, Duration.ZERO);
            }
            return failed(status == 404 ? notFound : "providerRejected", echo, receipt, kind);
        }
        return unknown(call, prior, echo, receipt, FailureKind.AVAILABILITY);
    }

    private MutationAttempt<O> accepted(Call call, O echo, Fence fence, Response response, Receipt receipt) {
        if (response.bodyFailure != null) return uncertain(echo, receipt, response.bodyFailure);
        JsonNode row;
        String id;
        try {
            row = AsanaQueries.field(AsanaClient.JSON.readTree(response.body), "data");
            id = AsanaQueries.text(row, "gid");
            if (!AsanaQueries.gid(id)) return uncertain(echo, receipt, FailureKind.PROTOCOL);
        } catch (IOException | IllegalArgumentException invalid) {
            return uncertain(echo, receipt, FailureKind.PROTOCOL);
        }
        O output;
        try {
            output = decode(row, id, echo);
        } catch (IllegalArgumentException invalid) {
            try {
                fence.recordProviderId(id);
            } catch (CheckpointException | DispatchNotAllowedException lost) {
                return uncertain(echo, receipt, FailureKind.PROTOCOL);
            }
            return retry(FailureKind.PROTOCOL, Duration.ZERO);
        }
        try {
            fence.recordProviderId(id);
        } catch (CheckpointException | DispatchNotAllowedException lost) {
            // Asana already confirmed this write. Losing the checkpoint cannot invalidate its
            // result.
        }
        return MutationAttempt.branch(success, output, receipt(call, id));
    }

    private MutationAttempt<O> credentialFailure(
            Fence fence, DispatchDecision decision, O echo, boolean terminal) {
        boolean couldHaveSent =
                decision.getMaximumPriorSends() > 0
                        || decision.getKind() != DecisionKind.SEND_ALLOWED
                        || decision.getMarker() != null
                                && !decision.getMarker().getProviderId().isEmpty();
        if (couldHaveSent && terminal)
            return uncertain(echo, Receipt.empty(), FailureKind.AUTHENTICATION);
        if (!couldHaveSent) {
            try {
                fence.recordNotSent();
            } catch (CheckpointException | DispatchNotAllowedException lost) {
                return retry(FailureKind.AVAILABILITY, Duration.ZERO);
            }
        }
        return terminal
                ? failed("defect", echo, Receipt.empty(), FailureKind.AUTHENTICATION)
                : retry(FailureKind.AVAILABILITY, Duration.ZERO);
    }

    private MutationAttempt<O> readBack(
            Call call, O echo, String id, SecretString token, Duration remaining)
            throws InterruptedException {
        Receipt receipt = receipt(call, id);
        Response response;
        try {
            response = exchange("GET", collection + "/" + id + query, token, null, remaining);
        } catch (IOException | AddressRefusalException unavailable) {
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
        if (response.status == 429) return retry(FailureKind.RATE_LIMIT, response.delay);
        if (response.status == 408 || response.status >= 500)
            return retry(FailureKind.AVAILABILITY, response.delay);
        if (response.status >= 200 && response.status < 300) {
            if (response.bodyFailure == FailureKind.TRANSPORT)
                return retry(FailureKind.TRANSPORT, Duration.ZERO);
            if (response.bodyFailure == null) {
                try {
                    JsonNode row =
                            AsanaQueries.field(AsanaClient.JSON.readTree(response.body), "data");
                    if (id.equals(AsanaQueries.text(row, "gid")))
                        return MutationAttempt.branch(success, decode(row, id, echo), receipt);
                } catch (IOException | IllegalArgumentException invalid) {
                    return uncertain(echo, receipt, FailureKind.PROTOCOL);
                }
            }
        }
        return uncertain(echo, receipt, FailureKind.PROTOCOL);
    }

    private Response exchange(
            String method, String path, SecretString token, JsonNode payload, Duration remaining)
            throws IOException, InterruptedException {
        if (remaining.isNegative() || remaining.isZero())
            throw new ProviderTransportException(true, null, null);
        try (ProviderHttpResponse response = client.send(method, path, token, payload, remaining)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            boolean success = status >= 200 && status < 300;
            try {
                String body =
                        new String(
                                response.readBoundedBody(
                                        success
                                                ? client.byteLimit()
                                                : ProviderHttp.MAX_ERROR_BODY_BYTES),
                                StandardCharsets.UTF_8);
                if (success && body.contains(token.reveal()))
                    return new Response(status, delay, "", FailureKind.PROTOCOL);
                return new Response(status, delay, body, null);
            } catch (BodyTooLargeException oversized) {
                return new Response(status, delay, "", FailureKind.RESPONSE_TOO_LARGE);
            } catch (IOException incomplete) {
                return new Response(status, delay, "", FailureKind.TRANSPORT);
            }
        }
    }

    private MutationAttempt<O> unknown(
            Call call, int prior, O echo, Receipt receipt, FailureKind kind) {
        return prior + 1 < call.getMaxSends()
                ? retry(kind, Duration.ZERO)
                : uncertain(echo, receipt, kind);
    }

    private MutationAttempt<O> canResend(Fence fence, FailureKind kind, Duration delay) {
        try {
            fence.recordCanResend();
        } catch (CheckpointException | DispatchNotAllowedException lost) {
            return retry(FailureKind.AVAILABILITY, delay);
        }
        return retry(kind, delay);
    }

    private Receipt receipt(Call call, String id) {
        return new Receipt(
                call.getId(),
                "asana",
                Rfc3339NanoTimestamp.now(),
                call.getIdempotencyKey(),
                id,
                "",
                null);
    }

    private MutationAttempt<O> retry(FailureKind kind, Duration delay) {
        return MutationAttempt.retry(
                new Failure(kind, "asana", operation, "The Asana operation must be retried"),
                delay);
    }

    private MutationAttempt<O> failed(String branch, O echo, Receipt receipt, FailureKind kind) {
        return MutationAttempt.branch(
                branch,
                echo,
                receipt,
                new Failure(kind, "asana", operation, "The Asana write failed"));
    }

    private MutationAttempt<O> uncertain(O echo, Receipt receipt, FailureKind kind) {
        return MutationAttempt.uncertain(
                echo,
                new Failure(kind, "asana", operation, "The Asana write could not be confirmed"),
                receipt);
    }

    static Rfc3339NanoTimestamp createdAt(JsonNode row) {
        String timestamp = AsanaQueries.text(row, "created_at");
        try {
            return timestamp.isEmpty()
                    ? null
                    : Rfc3339NanoTimestamp.fromInstant(
                            Rfc3339NanoTimestamp.fromWire(timestamp)
                                    .toOffsetDateTime()
                                    .toInstant());
        } catch (IllegalArgumentException | DateTimeException invalid) {
            return null;
        }
    }

    static boolean validText(String text) {
        return text.codePointCount(0, text.length()) <= 65536
                && text.codePoints()
                        .noneMatch(c ->
                                c == 127
                                        || (c < 32 && c != '\n' && c != '\r' && c != '\t')
                                        || (c >= 0xd800 && c <= 0xdfff));
    }

    private static final class Response {
        final int status;
        final Duration delay;
        final String body;
        final FailureKind bodyFailure;

        Response(int status, Duration delay, String body, FailureKind bodyFailure) {
            this.status = status;
            this.delay = delay;
            this.body = body;
            this.bodyFailure = bodyFailure;
        }
    }
}
