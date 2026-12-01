// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.hootsuite.HootsuiteClient.Exchange;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

final class SchedulePostOperation implements Mutation<SchedulePostInput, ScheduledPostReceipt> {
    private static final String OPERATION = "schedulePost";
    private static final MutationDefinition DEFINITION =
            HootsuiteClient.mutationDefinition(OPERATION);
    private static final ScheduledPostReceipt EMPTY = new ScheduledPostReceipt("", "", "");
    private final HootsuiteClient client;

    SchedulePostOperation(HootsuiteClient client) {
        this.client = client;
    }

    @Override
    public MutationDefinition definition() {
        return DEFINITION;
    }

    @Override
    public String idempotencyKey(CallId call, SchedulePostInput input) {
        return call.value();
    }

    @Override
    public MutationAttempt<ScheduledPostReceipt> invoke(Call call, SchedulePostInput input)
            throws InterruptedException {
        byte[] payload;
        try {
            payload = encode(input);
        } catch (IOException | IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, "Invalid Hootsuite scheduling input");
        }
        Fence fence;
        try {
            fence =
                    Fence.requiringDispatchCheckpoint(
                            call,
                            DEFINITION.getStepDefaults().getExecuteMethodTimeout(),
                            call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return failed(
                    "defect",
                    FailureKind.LOCAL_DEFECT,
                    "Hootsuite dispatch checkpoint is unavailable");
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED)
            return retry(
                    FailureKind.AVAILABILITY,
                    "Hootsuite dispatch checkpoint is unreadable",
                    Duration.ZERO);
        if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED
                || (decision.getMarker() != null
                        && !decision.getMarker().getProviderId().isEmpty()))
            return uncertain(
                    FailureKind.TRANSPORT,
                    "An earlier attempt may have scheduled the Hootsuite post");

        boolean prior = decision.getMaximumPriorSends() > 0;
        boolean canResend = decision.getMaximumPriorSends() + 1 < call.getMaxSends();
        HootsuiteCredentials keys;
        try {
            keys = client.resolveCredentials(call);
        } catch (ReauthorizationRequiredException terminal) {
            return localFailure(
                    fence, prior, FailureKind.AUTHENTICATION, "Invalid Hootsuite credentials");
        } catch (IOException unavailable) {
            if (!prior) recordNotSent(fence);
            return retry(
                    FailureKind.TRANSPORT, "Hootsuite credential resolution failed", Duration.ZERO);
        }
        ProviderHttpRequest request;
        try {
            request =
                    client.request("POST", "/v1/messages", keys)
                            .header("Content-Type", "application/json;charset=utf-8")
                            .body(payload)
                            .build();
        } catch (IllegalArgumentException invalid) {
            return localFailure(
                    fence, prior, FailureKind.LOCAL_DEFECT, "Invalid Hootsuite request");
        }

        Exchange exchange;
        try {
            exchange =
                    fence.dispatch(
                            deadline ->
                                    client.exchange(request, SchedulePostOperation::wasDeferred));
        } catch (CheckpointException
                | InsufficientAttemptTimeException
                | DispatchNotAllowedException unavailable) {
            return retry(FailureKind.TRANSPORT, "Hootsuite dispatch did not start", Duration.ZERO);
        } catch (WriteWindowTimeoutException timeout) {
            Integer status = timeout.getObservedStatus();
            if (status != null && (isSuccess(status) || wasDeferred(status)))
                return classify(
                        new Exchange(status, Duration.ZERO, null, FailureKind.TRANSPORT),
                        fence,
                        keys,
                        input,
                        prior,
                        canResend);
            return unknown(
                    canResend,
                    FailureKind.TRANSPORT,
                    "Hootsuite schedule outcome is unknown",
                    Duration.ZERO);
        } catch (IOException | AddressRefusalException unavailable) {
            if (unavailable instanceof AddressRefusalException
                    || (unavailable instanceof ProviderTransportException
                            && ((ProviderTransportException) unavailable).isProvablyNotSent())) {
                recordCanResend(fence);
                return retry(
                        FailureKind.TRANSPORT, "Hootsuite request was not sent", Duration.ZERO);
            }
            return unknown(
                    canResend,
                    FailureKind.TRANSPORT,
                    "Hootsuite schedule outcome is unknown",
                    Duration.ZERO);
        }
        return classify(exchange, fence, keys, input, prior, canResend);
    }

    private static MutationAttempt<ScheduledPostReceipt> classify(
            Exchange exchange,
            Fence fence,
            HootsuiteCredentials keys,
            SchedulePostInput input,
            boolean prior,
            boolean canResend) {
        int status = exchange.status;
        if (wasDeferred(status)) {
            if (!recordCanResend(fence))
                return retry(
                        FailureKind.AVAILABILITY,
                        "Hootsuite retry checkpoint is unavailable",
                        Duration.ZERO);
            return retry(
                    status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                    "Hootsuite did not schedule the message",
                    exchange.delay);
        }

        boolean success = isSuccess(status);
        if (success && exchange.readError != null)
            return uncertain(
                    FailureKind.TRANSPORT,
                    "Hootsuite accepted the request but its response could not be read");

        ScheduleAcknowledgment acknowledgment = acknowledgment(exchange.objectBody());
        if (acknowledgment != null) {
            if (!success || keys.containsSecret(acknowledgment.id))
                return uncertain(
                        FailureKind.PROTOCOL, "Hootsuite returned an unexpected schedule response");
            recordProviderId(fence, acknowledgment.id);
            if (status != 200
                    || !acknowledgment.single
                    || acknowledgment.state.isEmpty()
                    || keys.containsSecret(acknowledgment.state)
                    || (!acknowledgment.profile.isEmpty()
                            && !input.socialProfileId.equals(acknowledgment.profile)))
                return uncertain(
                        FailureKind.PROTOCOL,
                        "Hootsuite returned an unexpected schedule confirmation");
            return MutationAttempt.branch(
                    "scheduled",
                    new ScheduledPostReceipt(
                            acknowledgment.id, acknowledgment.state, input.socialProfileId),
                    Receipt.empty(),
                    null);
        }
        if (success)
            return uncertain(
                    FailureKind.PROTOCOL,
                    "Hootsuite accepted the request but its response is malformed");
        if (exchange.readError == null && DeleteMessageOperation.isDefiniteRefusalStatus(status)) {
            FailureKind kind =
                    status == 401
                            ? FailureKind.AUTHENTICATION
                            : status == 403
                                    ? FailureKind.AUTHORIZATION
                                    : FailureKind.PROVIDER_REJECTION;
            String message = "Hootsuite rejected HTTP " + status;
            if (prior) return uncertain(kind, message);
            recordCanResend(fence);
            return failed("providerRejected", kind, message);
        }
        return unknown(
                canResend,
                FailureKind.AVAILABILITY,
                "Hootsuite schedule outcome is unknown after HTTP " + status,
                exchange.delay);
    }

    private static byte[] encode(SchedulePostInput input) throws IOException {
        if (input == null
                || input.text.codePoints().allMatch(SchedulePostOperation::isProviderWhitespace)
                || !StandardCharsets.UTF_8.newEncoder().canEncode(input.text)
                || input.text.getBytes(StandardCharsets.UTF_8).length > 10_000)
            throw new IllegalArgumentException("Invalid Hootsuite post text");
        HootsuiteClient.messageId(input.socialProfileId);
        HootsuiteClient.utcTime(input.scheduledSendTime);
        ObjectNode payload = HootsuiteClient.JSON.createObjectNode();
        payload.put("text", input.text);
        payload.putArray("socialProfileIds").add(input.socialProfileId);
        payload.put("scheduledSendTime", input.scheduledSendTime);
        return HootsuiteClient.JSON.writeValueAsBytes(payload);
    }

    private static boolean isProviderWhitespace(int character) {
        return Character.isSpaceChar(character)
                || (character >= '\t' && character <= '\r')
                || character == 0x85;
    }

    private static boolean wasDeferred(int status) {
        return status == 429 || status == 503;
    }

    private static boolean isSuccess(int status) {
        return status >= 200 && status < 300;
    }

    private static ScheduleAcknowledgment acknowledgment(JsonNode document) {
        if (document == null) return null;
        JsonNode data = document.path("data");
        if (!data.isArray() || data.isEmpty()) return null;
        ScheduleAcknowledgment first = null;
        try {
            for (int index = 0; index < data.size(); index++) {
                JsonNode entry = data.get(index);
                if (entry.isNull()) continue;
                if (!entry.isObject()) return null;
                String id = HootsuiteClient.optionalString(entry, "id");
                String state = HootsuiteClient.optionalString(entry, "state");
                String profile =
                        HootsuiteClient.optionalString(
                                HootsuiteClient.optionalObject(entry, "socialProfile"), "id");
                if (index == 0 && !id.isEmpty())
                    first = new ScheduleAcknowledgment(id, state, profile, data.size() == 1);
            }
        } catch (IllegalArgumentException invalid) {
            return null;
        }
        return first;
    }

    private static final class ScheduleAcknowledgment {
        final String id;
        final String state;
        final String profile;
        final boolean single;

        ScheduleAcknowledgment(String id, String state, String profile, boolean single) {
            this.id = id;
            this.state = state;
            this.profile = profile;
            this.single = single;
        }
    }

    private static MutationAttempt<ScheduledPostReceipt> localFailure(
            Fence fence, boolean prior, FailureKind kind, String message) {
        if (prior) return uncertain(kind, message);
        recordNotSent(fence);
        return failed("defect", kind, message);
    }

    private static void recordNotSent(Fence fence) {
        try {
            fence.recordNotSent();
        } catch (CheckpointException | DispatchNotAllowedException ignored) {
            // No provider request was sent.
        }
    }

    private static boolean recordCanResend(Fence fence) {
        try {
            fence.recordCanResend();
            return true;
        } catch (CheckpointException | DispatchNotAllowedException ignored) {
            // The prior claim remains authoritative.
            return false;
        }
    }

    private static void recordProviderId(Fence fence, String id) {
        try {
            fence.recordProviderId(id);
        } catch (CheckpointException | DispatchNotAllowedException ignored) {
            // The claim still counts this send.
        }
    }

    private static MutationAttempt<ScheduledPostReceipt> unknown(
            boolean canResend, FailureKind kind, String message, Duration delay) {
        return canResend ? retry(kind, message, delay) : uncertain(kind, message);
    }

    private static MutationAttempt<ScheduledPostReceipt> failed(
            String branch, FailureKind kind, String message) {
        return MutationAttempt.branch(branch, EMPTY, Receipt.empty(), failure(kind, message));
    }

    private static MutationAttempt<ScheduledPostReceipt> retry(
            FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(failure(kind, message), delay);
    }

    private static MutationAttempt<ScheduledPostReceipt> uncertain(
            FailureKind kind, String message) {
        return MutationAttempt.uncertain(EMPTY, failure(kind, message), Receipt.empty());
    }

    private static Failure failure(FailureKind kind, String message) {
        return new Failure(kind, "hootsuite", OPERATION, message);
    }
}
