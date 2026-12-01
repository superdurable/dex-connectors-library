// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import io.superdurable.dexconnectors.pipedrive.PipedriveClient.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.IOException;
import java.time.*;

final class CreateObjectOperation implements Mutation<CreateObjectInput, CRMObject> {
    private static final String OPERATION = "createObject";
    private static final MutationDefinition DEFINITION =
            PipedriveClient.mutationDefinition(OPERATION);
    private final PipedriveClient client;

    CreateObjectOperation(PipedriveClient client) {
        this.client = client;
    }

    @Override
    public MutationDefinition definition() {
        return DEFINITION;
    }

    @Override
    public String idempotencyKey(CallId call, CreateObjectInput input) {
        return call.value();
    }

    @Override
    public MutationAttempt<CRMObject> invoke(Call call, CreateObjectInput input)
            throws InterruptedException {
        Fence fence;
        try {
            fence =
                    new Fence(
                            call,
                            DEFINITION.getStepDefaults().getExecuteMethodTimeout(),
                            Fence.DEFAULT_WRITE_WINDOW_FRACTION,
                            call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return failed(
                    "defect",
                    FailureKind.LOCAL_DEFECT,
                    "Pipedrive dispatch checkpoint is unavailable",
                    Receipt.empty());
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED) return checkpointRetry();
        if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED
                || decision.getKind() == DecisionKind.READ_BACK_THEN_RESEND_ALLOWED) {
            Marker marker = decision.getMarker();
            if (marker != null
                    && marker.getCallId().equals(call.getId())
                    && !marker.getProviderId().isEmpty())
                return readBack(call, input, marker.getProviderId());
            if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED)
                return uncertain(
                        FailureKind.TRANSPORT,
                        "Earlier Pipedrive creates cannot be confirmed",
                        PipedriveClient.receipt(call, "", null, null));
        }

        boolean earlier = decision.getMaximumPriorSends() > 0;
        boolean canResend = decision.getMaximumPriorSends() + 1 < call.getMaxSends();
        byte[] body;
        String path;
        try {
            body = WriteFields.create(input);
            path = ReadRequest.collection(input.objectType);
        } catch (IOException | IllegalArgumentException invalid) {
            return failed(
                    "defect", FailureKind.VALIDATION, "Invalid Pipedrive create", Receipt.empty());
        }
        Access access;
        try {
            access = client.startSession(call);
        } catch (SessionFailure problem) {
            if (!earlier) {
                try {
                    fence.recordNotSent();
                } catch (CheckpointException | DispatchNotAllowedException unavailable) {
                    return checkpointRetry();
                }
            }
            if (problem.retry) return retry(problem.kind, problem.getMessage(), Duration.ZERO);
            if (earlier)
                return uncertain(
                        problem.kind,
                        problem.getMessage(),
                        PipedriveClient.receipt(call, "", null, null));
            return failed(problem.branch, problem.kind, problem.getMessage(), Receipt.empty());
        }
        Exchange reply;
        try {
            reply =
                    fence.dispatch(
                            deadline ->
                                    client.exchange(
                                            access,
                                            "POST",
                                            path,
                                            body,
                                            System.nanoTime()
                                                    + Duration.between(Instant.now(), deadline)
                                                            .toNanos()));
        } catch (CheckpointException | InsufficientAttemptTimeException unavailable) {
            return checkpointRetry();
        } catch (DispatchNotAllowedException unavailable) {
            return unknown(
                    canResend,
                    FailureKind.TRANSPORT,
                    "Pipedrive create dispatch is unconfirmed",
                    Receipt.empty(),
                    Duration.ZERO);
        } catch (IOException unavailable) {
            return unknown(
                    canResend,
                    FailureKind.TRANSPORT,
                    "Pipedrive create outcome is unknown",
                    Receipt.empty(),
                    Duration.ZERO);
        }
        return classify(call, input.objectType, fence, access, reply, earlier, canResend);
    }

    private MutationAttempt<CRMObject> classify(
            Call call,
            String type,
            Fence fence,
            Access access,
            Exchange reply,
            boolean earlier,
            boolean canResend)
            throws InterruptedException {
        Receipt receipt = PipedriveClient.receipt(call, "", reply, access);
        if (reply.status == 401 && client.renew(call, access))
            return recordCanResend(fence)
                    ? retry(
                            FailureKind.AUTHENTICATION,
                            "Pipedrive access token renewed",
                            Duration.ZERO)
                    : checkpointRetry();
        if (reply.readError == FailureKind.LOCAL_DEFECT && !earlier)
            return failed("defect", reply.kind(), reply.message(), receipt);
        if ((reply.wasNotSent && reply.kind() == FailureKind.TRANSPORT)
                || reply.kind() == FailureKind.RATE_LIMIT
                || reply.status == 503) {
            return recordCanResend(fence)
                    ? retry(reply.kind(), reply.message(), reply.retryDelay())
                    : checkpointRetry();
        }
        if (reply.isSuccess()) {
            if (reply.readError != null) return uncertain(reply.kind(), reply.message(), receipt);
            try {
                CRMObject record =
                        PipedriveRecords.full(type, PipedriveRecords.data(reply.document(access)));
                try {
                    fence.recordProviderId(record.id);
                } catch (CheckpointException | DispatchNotAllowedException unavailable) {
                    // The provider response confirms creation.
                }
                return MutationAttempt.branch(
                        "created",
                        record,
                        PipedriveClient.receipt(call, record.id, reply, access),
                        null);
            } catch (IOException | IllegalArgumentException invalid) {
                return uncertain(
                        FailureKind.PROTOCOL,
                        "Pipedrive accepted creation but returned invalid data",
                        receipt);
            }
        }
        if (reply.isDefiniteRefusal()) {
            if (earlier) return uncertain(reply.kind(), reply.message(), receipt);
            return recordCanResend(fence)
                    ? failed("providerRejected", reply.kind(), reply.message(), receipt)
                    : checkpointRetry();
        }
        return unknown(canResend, reply.kind(), reply.message(), receipt, reply.retryDelay());
    }

    private MutationAttempt<CRMObject> readBack(Call call, CreateObjectInput input, String id)
            throws InterruptedException {
        GetObjectInput lookup;
        String path;
        try {
            lookup = new GetObjectInput(input == null ? "" : input.objectType, id);
            path = ReadRequest.get(lookup);
        } catch (IllegalArgumentException invalid) {
            return uncertain(
                    FailureKind.VALIDATION,
                    "Pipedrive create checkpoint cannot be read",
                    PipedriveClient.receipt(call, "", null, null));
        }
        Access access;
        try {
            access = client.startSession(call);
        } catch (SessionFailure problem) {
            if (problem.retry) return retry(problem.kind, problem.getMessage(), Duration.ZERO);
            return uncertain(
                    problem.kind,
                    problem.getMessage(),
                    PipedriveClient.receipt(call, id, null, null));
        }
        Exchange reply = client.exchangeWithRenewal(call, access, "GET", path, null);
        if (reply.shouldRetry()) return retry(reply.kind(), reply.message(), reply.retryDelay());
        Receipt receipt = PipedriveClient.receipt(call, id, reply, access);
        if (!reply.isSuccess() || reply.readError != null)
            return uncertain(reply.kind(), reply.message(), receipt);
        try {
            return MutationAttempt.branch(
                    "created", PipedriveRecords.get(lookup, reply.document(access)), receipt, null);
        } catch (IOException | IllegalArgumentException invalid) {
            return uncertain(
                    FailureKind.PROTOCOL,
                    "Pipedrive read-back returned invalid record data",
                    receipt);
        }
    }

    private static boolean recordCanResend(Fence fence) {
        try {
            fence.recordCanResend();
            return true;
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            return false;
        }
    }

    private static MutationAttempt<CRMObject> unknown(
            boolean canResend, FailureKind kind, String message, Receipt receipt, Duration delay) {
        return canResend ? retry(kind, message, delay) : uncertain(kind, message, receipt);
    }

    private static MutationAttempt<CRMObject> checkpointRetry() {
        return retry(
                FailureKind.AVAILABILITY,
                "Pipedrive dispatch checkpoint could not be recorded",
                Duration.ZERO);
    }

    private static MutationAttempt<CRMObject> retry(
            FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(failure(kind, message), delay);
    }

    private static MutationAttempt<CRMObject> uncertain(
            FailureKind kind, String message, Receipt receipt) {
        return MutationAttempt.uncertain(
                PipedriveClient.EMPTY_RECORD, failure(kind, message), receipt);
    }

    private static MutationAttempt<CRMObject> failed(
            String branch, FailureKind kind, String message, Receipt receipt) {
        return MutationAttempt.branch(
                branch, PipedriveClient.EMPTY_RECORD, receipt, failure(kind, message));
    }

    private static Failure failure(FailureKind kind, String message) {
        return new Failure(kind, PipedriveClient.PROVIDER, OPERATION, message);
    }
}
