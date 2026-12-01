// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import static io.superdurable.dexconnectors.trello.TrelloClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.IOException;
import java.time.DateTimeException;
import java.time.Duration;
import java.time.Instant;

abstract class LimitedCardWrite<I, O> extends CardMutation<I, O> {
    private final String successBranch;
    private final String notFoundBranch;

    LimitedCardWrite(
            TrelloClient client, String operation, String successBranch, String notFoundBranch) {
        super(client, operation);
        this.successBranch = successBranch;
        this.notFoundBranch = notFoundBranch;
    }

    abstract O echo(I input);

    abstract String resourceId(O echo);

    abstract String path(O echo);

    abstract JsonNode payload(I input, O echo);

    abstract O decode(JsonNode body, O echo, String createdId);

    @Override
    public final MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
        O echo = echo(input);
        byte[] body;
        try {
            if (input == null) throw new IllegalArgumentException("Trello input is required");
            body = encode(payload(input, echo));
        } catch (DateTimeException | IllegalArgumentException invalid) {
            return defect(echo, invalid.getMessage());
        }
        String id = resourceId(echo);
        String path = path(echo);
        Fence fence;
        try {
            fence =
                    new Fence(
                            call,
                            definition().getStepDefaults().getExecuteMethodTimeout(),
                            Fence.DEFAULT_WRITE_WINDOW_FRACTION,
                            call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return MutationAttempt.branch(
                    "defect",
                    echo,
                    Receipt.empty(),
                    failure(
                            operation,
                            FailureKind.LOCAL_DEFECT,
                            "Trello dispatch checkpoint could not start"));
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED) return checkpointRetry(Duration.ZERO);
        if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED
                || (decision.getMarker() != null
                        && !decision.getMarker().getProviderId().isEmpty())) {
            return MutationAttempt.uncertain(
                    echo,
                    failure(
                            operation,
                            FailureKind.TRANSPORT,
                            "An earlier Trello write may have taken effect"),
                    Receipt.empty());
        }
        boolean hasPriorSend = decision.getMaximumPriorSends() > 0;
        boolean canResendUnknown = decision.getMaximumPriorSends() + 1 < call.getMaxSends();
        Session session;
        try {
            session = client.startSession(call);
        } catch (SessionFailure problem) {
            if (!hasPriorSend) {
                try {
                    fence.recordNotSent();
                } catch (CheckpointException | DispatchNotAllowedException unavailable) {
                    return checkpointRetry(Duration.ZERO);
                }
            }
            Failure cause = failure(operation, problem.kind, problem.getMessage());
            if (problem.branch.isEmpty()) return MutationAttempt.retry(cause);
            return hasPriorSend
                    ? MutationAttempt.uncertain(echo, cause, Receipt.empty())
                    : MutationAttempt.branch(problem.branch, echo, Receipt.empty(), cause);
        }
        Exchange response;
        try {
            response =
                    fence.dispatch(
                            deadline ->
                                    client.exchange(
                                            session,
                                            "POST",
                                            path,
                                            body,
                                            System.nanoTime()
                                                    + Duration.between(Instant.now(), deadline)
                                                            .toNanos()));
        } catch (CheckpointException | InsufficientAttemptTimeException unavailable) {
            return checkpointRetry(Duration.ZERO);
        } catch (DispatchNotAllowedException invalid) {
            Failure cause =
                    failure(operation, FailureKind.LOCAL_DEFECT, "Trello dispatch was not allowed");
            return hasPriorSend
                    ? MutationAttempt.uncertain(echo, cause, Receipt.empty())
                    : MutationAttempt.branch("defect", echo, Receipt.empty(), cause);
        } catch (IOException unavailable) {
            return unknown(echo, canResendUnknown, FailureKind.TRANSPORT, Receipt.empty());
        }
        Receipt receipt = receipt(call, id, response, session);
        if (response.accepted()) return accepted(call, session, fence, response, echo, receipt);
        if (response.status == 429
                || response.status == 503
                || (response.wasNotSent && response.readError != FailureKind.LOCAL_DEFECT)) {
            Duration delay = response.retryDelay();
            return canResend(fence)
                    ? MutationAttempt.retry(response.failure(operation), delay)
                    : checkpointRetry(delay);
        }
        if (response.definitelyRefused() || response.readError == FailureKind.LOCAL_DEFECT) {
            Failure cause = response.failure(operation);
            if (hasPriorSend) return MutationAttempt.uncertain(echo, cause, receipt);
            if (!canResend(fence)) return checkpointRetry(Duration.ZERO);
            String branch =
                    response.readError == FailureKind.LOCAL_DEFECT
                            ? "defect"
                            : response.status == 404 ? notFoundBranch : "providerRejected";
            return MutationAttempt.branch(branch, echo, receipt, cause);
        }
        FailureKind kind =
                response.hasIncompleteBody
                        ? FailureKind.TRANSPORT
                        : response.status == 409 ? FailureKind.CONFLICT : FailureKind.AVAILABILITY;
        return unknown(echo, canResendUnknown, kind, receipt);
    }

    private MutationAttempt<O> accepted(
            Call call, Session session, Fence fence, Exchange exchange, O echo, Receipt receipt)
            throws InterruptedException {
        if (exchange.successful()) {
            try {
                CardRecords.requireObject(exchange.body);
                String createdId = CardRecords.requiredId(CardRecords.text(exchange.body, "id"));
                O output = decode(exchange.body, echo, createdId);
                try {
                    fence.recordProviderId(createdId);
                } catch (CheckpointException | DispatchNotAllowedException unavailable) {
                    // The provider response already confirms the write.
                }
                return MutationAttempt.branch(
                        successBranch, output, receipt(call, createdId, exchange, session), null);
            } catch (DateTimeException | IllegalArgumentException invalid) {
                // An accepted write with an unreadable reference must never be resent.
            }
        }
        FailureKind kind = exchange.readError == null ? FailureKind.PROTOCOL : exchange.readError;
        return MutationAttempt.uncertain(
                echo,
                failure(operation, kind, "Trello accepted the write without a usable reference"),
                receipt);
    }

    private MutationAttempt<O> unknown(
            O echo, boolean canResend, FailureKind kind, Receipt receipt) {
        Failure cause = failure(operation, kind, "Trello write outcome is unknown");
        return canResend
                ? MutationAttempt.retry(cause)
                : MutationAttempt.uncertain(echo, cause, receipt);
    }

    private MutationAttempt<O> checkpointRetry(Duration delay) {
        return retry(FailureKind.AVAILABILITY, "Trello dispatch checkpoint is unavailable", delay);
    }

    private static boolean canResend(Fence fence) throws InterruptedException {
        try {
            fence.recordCanResend();
            return true;
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            return false;
        }
    }
}
