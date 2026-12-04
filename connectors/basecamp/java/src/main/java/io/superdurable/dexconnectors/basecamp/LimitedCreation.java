// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dexconnectors.basecamp.ResourceActions.Change;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.function.Function;
import java.util.function.Supplier;

final class LimitedCreation<I, O> implements Mutation<I, O> {
    private final BasecampHttpClient client;
    final String operation, success;
    final MutationDefinition definition;
    final Supplier<O> empty;
    final Function<I, Change<O>> request;

    LimitedCreation(
            BasecampHttpClient client,
            String operation,
            String success,
            Supplier<O> empty,
            Function<I, Change<O>> request) {
        this.client = client;
        this.operation = operation;
        this.success = success;
        this.empty = empty;
        this.request = request;
        definition = BasecampHttpClient.loadMutationDefinition(operation);
    }

    public MutationDefinition definition() {
        return definition;
    }

    public String idempotencyKey(CallId id, I input) {
        return id.toString();
    }

    private Failure failure(FailureKind kind, String message) {
        return new Failure(kind, "basecamp", operation, message);
    }

    private MutationAttempt<O> failed(String branch, FailureKind kind, String message) {
        return MutationAttempt.branch(branch, empty.get(), Receipt.empty(), failure(kind, message));
    }

    private MutationAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(failure(kind, message), delay);
    }

    public MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
        Change<O> value;
        try {
            value = request.apply(input);
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, "Invalid Basecamp creation input");
        }
        Fence fence;
        try {
            fence =
                    Fence.requiringDispatchCheckpoint(
                            call,
                            definition.getStepDefaults().getExecuteMethodTimeout(),
                            call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.LOCAL_DEFECT, "Invalid dispatch fence");
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED)
            return retry(
                    FailureKind.TRANSPORT,
                    "Dispatch checkpoint could not be trusted",
                    Duration.ZERO);
        if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED)
            return MutationAttempt.uncertain(
                    empty.get(),
                    failure(FailureKind.TRANSPORT, "Basecamp creation could not be confirmed"),
                    Receipt.empty());
        boolean prior = decision.getMaximumPriorSends() > 0;
        BasecampHttpClient.Response reply;
        try {
            reply =
                    fence.dispatch(
                            deadline ->
                                    client.exchange(
                                            call,
                                            "POST",
                                            value.path,
                                            value.payload
                                                    .toString()
                                                    .getBytes(StandardCharsets.UTF_8)));
        } catch (BasecampHttpClient.ExchangeFailure error) {
            if (error.status == 429 || error.status == 503) {
                if (!canResend(fence))
                    return retry(
                            FailureKind.AVAILABILITY,
                            "Basecamp resend checkpoint is unavailable",
                            Duration.ZERO);
                return retry(error.kind, error.getMessage(), error.delay);
            }
            if (!prior && error.kind == FailureKind.AUTHENTICATION)
                return failed("defect", error.kind, error.getMessage());
            return retry(
                    FailureKind.TRANSPORT, "Basecamp creation outcome is unknown", error.delay);
        } catch (CheckpointException
                | DispatchNotAllowedException
                | InsufficientAttemptTimeException deferred) {
            return retry(FailureKind.AVAILABILITY, "Basecamp dispatch was deferred", Duration.ZERO);
        } catch (IOException unknown) {
            return retry(
                    FailureKind.TRANSPORT, "Basecamp creation outcome is unknown", Duration.ZERO);
        }
        if (reply.status != 201) {
            if (!prior
                    && WriteAcknowledgement.definiteRefusal(reply.status, reply.body)
                    && canResend(fence))
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Basecamp rejected creation");
            return retry(
                    FailureKind.TRANSPORT, "Basecamp creation outcome is unknown", Duration.ZERO);
        }
        try {
            return MutationAttempt.branch(
                    success, value.acknowledgement.decode(reply.body), Receipt.empty());
        } catch (IOException invalid) {
            return retry(
                    FailureKind.PROTOCOL,
                    "Basecamp returned an invalid creation acknowledgement",
                    Duration.ZERO);
        }
    }

    private boolean canResend(Fence fence) {
        try {
            fence.recordCanResend();
            return true;
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            return false;
        }
    }
}
