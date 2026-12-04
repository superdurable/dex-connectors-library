// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import static io.superdurable.dexconnectors.freshdesk.FreshdeskClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.IOException;
import java.time.DateTimeException;
import java.time.Duration;
import java.time.Instant;

abstract class LimitedTicketWrite<I, O> extends TicketMutation<I, O> {
    private final String success;
    private final boolean canReturnNotFound;

    LimitedTicketWrite(
            FreshdeskClient client,
            String operation,
            O empty,
            String success,
            boolean canReturnNotFound) {
        super(client, operation, empty);
        this.success = success;
        this.canReturnNotFound = canReturnNotFound;
    }

    abstract boolean valid(I input);

    abstract String writePath(I input);

    abstract JsonNode payload(I input);

    abstract O decode(JsonNode body, I input);

    abstract long identifier(O output);

    abstract ReadBack<O> readBack(Call call, Session session, long id, I input)
            throws InterruptedException;

    @Override
    public final MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
        if (!valid(input)) return defect("Invalid Freshdesk write input");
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
                    empty,
                    Receipt.empty(),
                    failure(
                            operation,
                            FailureKind.LOCAL_DEFECT,
                            "Freshdesk dispatch checkpoint could not start"));
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED) return checkpointRetry();
        String saved = decision.getMarker() == null ? "" : decision.getMarker().getProviderId();
        long savedId = 0;
        if (!saved.isEmpty()) {
            try {
                savedId = Long.parseLong(saved);
            } catch (NumberFormatException invalid) {
                // The malformed checkpoint still proves acceptance.
            }
            if (savedId <= 0)
                return uncertain(
                        failure(operation, FailureKind.PROTOCOL, "Invalid saved Freshdesk ID"),
                        Receipt.empty());
        }
        if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED && savedId == 0)
            return uncertain(
                    failure(
                            operation,
                            FailureKind.TRANSPORT,
                            "Earlier Freshdesk writes could not be confirmed at the send cap"),
                    Receipt.empty());

        boolean first = savedId == 0 && decision.getMaximumPriorSends() == 0;
        Session session;
        try {
            session = client.startSession(call);
        } catch (SessionFailure problem) {
            if (first) {
                try {
                    fence.recordNotSent();
                } catch (CheckpointException | DispatchNotAllowedException unavailable) {
                    return checkpointRetry();
                }
            }
            Failure cause = failure(operation, problem.kind, problem.getMessage());
            if (problem.branch.isEmpty()) return MutationAttempt.retry(cause);
            return first
                    ? MutationAttempt.branch(problem.branch, empty, Receipt.empty(), cause)
                    : uncertain(cause, Receipt.empty());
        }
        if (savedId != 0) return confirm(readBack(call, session, savedId, input), true);
        byte[] body;
        try {
            body = JSON.writeValueAsBytes(payload(input));
        } catch (IOException invalid) {
            return MutationAttempt.retry(
                    failure(
                            operation,
                            FailureKind.LOCAL_DEFECT,
                            "Freshdesk write could not be encoded"));
        }
        Exchange exchange;
        boolean canResend = decision.getMaximumPriorSends() + 1 < call.getMaxSends();
        String path = writePath(input);
        try {
            exchange =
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
        } catch (CheckpointException
                | InsufficientAttemptTimeException
                | DispatchNotAllowedException unavailable) {
            return checkpointRetry();
        } catch (IOException unavailable) {
            return unknown(
                    canResend,
                    failure(operation, FailureKind.TRANSPORT, "Freshdesk write outcome is unknown"),
                    Receipt.empty(),
                    Duration.ZERO);
        }
        return finish(call, input, fence, session, exchange, first, canResend);
    }

    private MutationAttempt<O> finish(
            Call call,
            I input,
            Fence fence,
            Session session,
            Exchange exchange,
            boolean first,
            boolean canResend)
            throws InterruptedException {
        if (exchange.successful()) {
            try {
                O output = decode(exchange.body, input);
                long id = identifier(output);
                saveId(fence, id);
                return MutationAttempt.branch(
                        success, output, receipt(call, id, exchange, session), null);
            } catch (IllegalArgumentException | DateTimeException invalid) {
                // An accepted write can still be confirmed by its provider ID.
            }
        }
        long id = acceptedId(exchange.body);
        if (id > 0) {
            boolean saved = saveId(fence, id);
            return confirm(readBack(call, session, id, input), saved);
        }
        Receipt receipt = receipt(call, 0, exchange, session);
        if (exchange.accepted()) {
            Failure cause =
                    exchange.readError != null
                            ? exchange.failure(operation)
                            : failure(
                                    operation,
                                    FailureKind.PROTOCOL,
                                    "Freshdesk accepted the write without a usable record ID");
            return uncertain(cause, receipt);
        }
        if (exchange.canRetryUnsent()) {
            // If the checkpoint fails, the prior claim still counts toward the cap.
            recordCanResend(fence);
            return retry(exchange);
        }
        if (exchange.definitelyRefused() || exchange.readError == FailureKind.LOCAL_DEFECT) {
            if (!first) return uncertain(exchange.failure(operation), receipt);
            if (!recordCanResend(fence)) return checkpointRetry();
            String branch =
                    exchange.readError == FailureKind.LOCAL_DEFECT
                            ? "defect"
                            : exchange.status == 404 && canReturnNotFound
                                    ? "notFound"
                                    : "providerRejected";
            return MutationAttempt.branch(branch, empty, receipt, exchange.failure(operation));
        }
        return unknown(canResend, exchange.failure(operation), receipt, exchange.retryDelay());
    }

    private MutationAttempt<O> confirm(ReadBack<O> readBack, boolean saved) {
        if (readBack.value != null)
            return MutationAttempt.branch(success, readBack.value, readBack.receipt, null);
        if (saved && readBack.retry) return MutationAttempt.retry(readBack.failure, readBack.delay);
        return uncertain(readBack.failure, readBack.receipt);
    }

    final ReadBack<O> failedRead(Call call, Session session, long id, Exchange exchange) {
        return new ReadBack<>(
                null,
                receipt(call, id, exchange, session),
                exchange.failure(operation),
                exchange.shouldRetry(),
                exchange.retryDelay());
    }

    final ReadBack<O> invalidRead(Receipt receipt) {
        return new ReadBack<>(
                null,
                receipt,
                failure(
                        operation,
                        FailureKind.PROTOCOL,
                        "Freshdesk could not confirm the accepted record"),
                false,
                Duration.ZERO);
    }

    private MutationAttempt<O> unknown(
            boolean canResend, Failure failure, Receipt receipt, Duration delay) {
        return canResend ? MutationAttempt.retry(failure, delay) : uncertain(failure, receipt);
    }

    private MutationAttempt<O> uncertain(Failure failure, Receipt receipt) {
        return MutationAttempt.uncertain(empty, failure, receipt);
    }

    private MutationAttempt<O> checkpointRetry() {
        return MutationAttempt.retry(
                failure(
                        operation,
                        FailureKind.AVAILABILITY,
                        "Freshdesk dispatch checkpoint is unavailable"));
    }

    static long acceptedId(JsonNode body) {
        if (body == null || !body.isObject()) return 0;
        JsonNode id = body.path("id");
        return id.isIntegralNumber() && id.canConvertToLong() ? Math.max(0, id.longValue()) : 0;
    }

    private static boolean saveId(Fence fence, long id) throws InterruptedException {
        try {
            fence.recordProviderId(Long.toString(id));
            return true;
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            return false;
        }
    }

    private static boolean recordCanResend(Fence fence) throws InterruptedException {
        try {
            fence.recordCanResend();
            return true;
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            return false;
        }
    }

    static final class ReadBack<O> {
        final O value;
        final Receipt receipt;
        final Failure failure;
        final boolean retry;
        final Duration delay;

        ReadBack(O value, Receipt receipt) {
            this(value, receipt, null, false, Duration.ZERO);
        }

        ReadBack(O value, Receipt receipt, Failure failure, boolean retry, Duration delay) {
            this.value = value;
            this.receipt = receipt;
            this.failure = failure;
            this.retry = retry;
            this.delay = delay;
        }
    }
}
