// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import static io.superdurable.dexconnectors.pipedrive.PipedriveClient.receipt;

import io.superdurable.dexconnectors.pipedrive.PipedriveClient.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class UpsertObjectOperation implements Mutation<UpsertObjectInput, UpsertedObject> {
    private static final String OPERATION = "upsertObject";
    private static final MutationDefinition DEFINITION =
            PipedriveClient.mutationDefinition(OPERATION);
    private static final UpsertedObject EMPTY =
            new UpsertedObject(PipedriveClient.EMPTY_RECORD, false, null);
    private final PipedriveClient client;

    UpsertObjectOperation(PipedriveClient client) {
        this.client = client;
    }

    @Override
    public MutationDefinition definition() {
        return DEFINITION;
    }

    @Override
    public String idempotencyKey(CallId call, UpsertObjectInput input) {
        return call.value();
    }

    @Override
    public MutationAttempt<UpsertedObject> invoke(Call call, UpsertObjectInput input)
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
        UpsertRequest request;
        try {
            request = UpsertRequest.build(input);
        } catch (IOException | IllegalArgumentException invalid) {
            return failed(
                    "defect", FailureKind.VALIDATION, "Invalid Pipedrive upsert", Receipt.empty());
        }

        boolean earlier =
                decision.getKind() != DecisionKind.SEND_ALLOWED
                        || decision.getMaximumPriorSends() > 0;
        Marker marker = decision.getMarker();
        String savedId =
                marker != null && marker.getCallId().equals(call.getId())
                        ? marker.getProviderId()
                        : "";
        Access access;
        try {
            access = client.startSession(call);
        } catch (SessionFailure problem) {
            if (!earlier && !recordNotSent(fence)) return checkpointRetry();
            if (problem.retry) return retry(problem.kind, problem.getMessage(), Duration.ZERO);
            if (earlier)
                return uncertain(
                        problem.kind, problem.getMessage(), receipt(call, savedId, null, null));
            return failed(problem.branch, problem.kind, problem.getMessage(), Receipt.empty());
        }

        if (earlier && !savedId.isEmpty())
            return resumeSavedRecord(call, request, fence, access, savedId);
        Matches search = findMatches(call, request, access);
        Receipt receipt = receipt(call, "", search.reply, access);
        if (!search.confirmed()) return failedLookup(fence, earlier, search.reply, receipt, false);
        if (search.ids.size() > 1 || search.more) {
            String message = "Several Pipedrive records carry the identity value";
            if (earlier) return uncertain(FailureKind.CONFLICT, message, receipt);
            return MutationAttempt.branch(
                    "multipleMatches",
                    new UpsertedObject(PipedriveClient.EMPTY_RECORD, false, search.ids),
                    receipt,
                    failure(FailureKind.CONFLICT, message));
        }
        if (search.ids.size() == 1)
            return updateMatch(call, request, fence, access, search.ids.get(0), earlier);
        if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED
                || decision.getMaximumPriorSends() >= call.getMaxSends())
            return uncertain(
                    FailureKind.TRANSPORT,
                    "Pipedrive search found no record at the send cap",
                    receipt);
        return createRecord(call, request, fence, access, earlier);
    }

    private MutationAttempt<UpsertedObject> resumeSavedRecord(
            Call call, UpsertRequest request, Fence fence, Access access, String id)
            throws InterruptedException {
        RecordRead read = readRecord(call, request.objectType, access, id, null);
        Receipt receipt = receipt(call, id, read.reply, access);
        if (read.object == null) return failedLookup(fence, true, read.reply, receipt, false);
        if (request.updateBody == null) return completed(read.object, false, receipt);
        return updateMatch(call, request, fence, access, id, true);
    }

    private MutationAttempt<UpsertedObject> updateMatch(
            Call call,
            UpsertRequest request,
            Fence fence,
            Access access,
            String id,
            boolean earlier)
            throws InterruptedException {
        RecordRead read = readRecord(call, request.objectType, access, id, request.updateBody);
        Receipt receipt = receipt(call, id, read.reply, access);
        return read.object == null
                ? failedLookup(fence, earlier, read.reply, receipt, request.updateBody != null)
                : completed(read.object, false, receipt);
    }

    private MutationAttempt<UpsertedObject> createRecord(
            Call call, UpsertRequest request, Fence fence, Access access, boolean earlier)
            throws InterruptedException {
        Exchange reply;
        String path = ReadRequest.collection(request.objectType);
        try {
            reply =
                    fence.dispatch(
                            deadline ->
                                    client.exchange(
                                            access,
                                            "POST",
                                            path,
                                            request.createBody,
                                            System.nanoTime()
                                                    + Duration.between(Instant.now(), deadline)
                                                            .toNanos()));
        } catch (CheckpointException | InsufficientAttemptTimeException unavailable) {
            return checkpointRetry();
        } catch (DispatchNotAllowedException | IOException unavailable) {
            return retry(
                    FailureKind.TRANSPORT,
                    "Pipedrive create dispatch is unconfirmed",
                    Duration.ZERO);
        }

        Receipt receipt = receipt(call, "", reply, access);
        if (reply.status == 401 && client.renew(call, access))
            return retryUnprocessed(
                    fence, reply.kind(), "Pipedrive access token renewed", Duration.ZERO);
        if (reply.readError == FailureKind.LOCAL_DEFECT) {
            return earlier
                    ? uncertain(reply.kind(), reply.message(), receipt)
                    : failed("defect", reply.kind(), reply.message(), receipt);
        }
        if ((reply.wasNotSent && reply.kind() == FailureKind.TRANSPORT)
                || reply.kind() == FailureKind.RATE_LIMIT
                || reply.status == 503)
            return retryUnprocessed(fence, reply.kind(), reply.message(), reply.retryDelay());
        if (reply.isSuccess()) {
            if (reply.readError == null) {
                try {
                    CRMObject record =
                            PipedriveRecords.full(
                                    request.objectType,
                                    PipedriveRecords.data(reply.document(access)));
                    recordProviderId(fence, record.id);
                    return completed(record, true, receipt(call, record.id, reply, access));
                } catch (IOException | IllegalArgumentException unusable) {
                    // Continue with identity read-back after an unusable confirmation.
                }
            }
            return confirmAcceptedCreate(call, request, fence, access, receipt, reply);
        }
        if (reply.isDefiniteRefusal()) {
            if (earlier) return uncertain(reply.kind(), reply.message(), receipt);
            return recordCanResend(fence)
                    ? failed("providerRejected", reply.kind(), reply.message(), receipt)
                    : checkpointRetry();
        }
        return retry(reply.kind(), reply.message(), reply.retryDelay());
    }

    private MutationAttempt<UpsertedObject> confirmAcceptedCreate(
            Call call,
            UpsertRequest request,
            Fence fence,
            Access access,
            Receipt receipt,
            Exchange accepted)
            throws InterruptedException {
        Matches search = findMatches(call, request, access);
        if (!search.confirmed() || search.ids.size() != 1 || search.more)
            return uncertain(
                    FailureKind.PROTOCOL,
                    "Pipedrive accepted creation but identity read-back did not confirm one record",
                    receipt);
        String id = search.ids.get(0);
        boolean saved = recordProviderId(fence, id);
        RecordRead read = readRecord(call, request.objectType, access, id, null);
        if (read.object == null) {
            if (saved && read.reply.shouldRetry())
                return retry(read.reply.kind(), read.reply.message(), read.reply.retryDelay());
            return uncertain(read.reply.kind(), read.reply.message(), receipt);
        }
        return completed(read.object, true, receipt(call, id, accepted, access));
    }

    private Matches findMatches(Call call, UpsertRequest request, Access access)
            throws InterruptedException {
        Exchange reply = client.exchangeWithRenewal(call, access, "GET", request.searchPath, null);
        if (!reply.isSuccess() || reply.readError != null) return new Matches(reply, null, false);
        try {
            ObjectPage page = PipedriveRecords.search(request.searchInput, reply.document(access));
            List<String> ids = new ArrayList<>();
            for (CRMObject candidate : page.objects) {
                if (request.isIdentityOf(candidate)) ids.add(candidate.id);
            }
            return new Matches(reply, ids, !page.nextCursor.isEmpty());
        } catch (IOException | IllegalArgumentException invalid) {
            return new Matches(reply.invalidRecord(), null, false);
        }
    }

    private RecordRead readRecord(Call call, String type, Access access, String id, byte[] body)
            throws InterruptedException {
        GetObjectInput lookup = new GetObjectInput(type, id);
        String path;
        try {
            path = ReadRequest.get(lookup);
        } catch (IllegalArgumentException invalid) {
            return new RecordRead(new Exchange(0, null, null, FailureKind.PROTOCOL, true), null);
        }
        Exchange reply =
                client.exchangeWithRenewal(
                        call, access, body == null ? "GET" : "PATCH", path, body);
        if (!reply.isSuccess() || reply.readError != null) return new RecordRead(reply, null);
        try {
            return new RecordRead(reply, PipedriveRecords.get(lookup, reply.document(access)));
        } catch (IOException | IllegalArgumentException invalid) {
            return new RecordRead(reply.invalidRecord(), null);
        }
    }

    private static MutationAttempt<UpsertedObject> failedLookup(
            Fence fence, boolean earlier, Exchange reply, Receipt receipt, boolean write) {
        boolean retryable =
                reply.shouldRetry()
                        || (write
                                && reply.status != 0
                                && !reply.isSuccess()
                                && !reply.isDefiniteRefusal());
        if (retryable) {
            if (!earlier && !recordNotSent(fence)) return checkpointRetry();
            return retry(reply.kind(), reply.message(), reply.retryDelay());
        }
        if (earlier) return uncertain(reply.kind(), reply.message(), receipt);
        String branch = "providerRejected";
        if (reply.readError == FailureKind.LOCAL_DEFECT) branch = "defect";
        else if (reply.readError == FailureKind.PROTOCOL
                || (reply.isSuccess() && reply.readError == FailureKind.RESPONSE_TOO_LARGE))
            branch = "invalidResponse";
        return failed(branch, reply.kind(), reply.message(), receipt);
    }

    private static final class Matches {
        final Exchange reply;
        final List<String> ids;
        final boolean more;

        Matches(Exchange reply, List<String> ids, boolean more) {
            this.reply = reply;
            this.ids = ids;
            this.more = more;
        }

        boolean confirmed() {
            return ids != null;
        }
    }

    private static final class RecordRead {
        final Exchange reply;
        final CRMObject object;

        RecordRead(Exchange reply, CRMObject object) {
            this.reply = reply;
            this.object = object;
        }
    }

    private static boolean recordNotSent(Fence fence) {
        try {
            fence.recordNotSent();
            return true;
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            return false;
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

    private static boolean recordProviderId(Fence fence, String id) {
        try {
            fence.recordProviderId(id);
            return true;
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            return false;
        }
    }

    private static MutationAttempt<UpsertedObject> retryUnprocessed(
            Fence fence, FailureKind kind, String message, Duration delay) {
        return recordCanResend(fence) ? retry(kind, message, delay) : checkpointRetry();
    }

    private static MutationAttempt<UpsertedObject> checkpointRetry() {
        return retry(
                FailureKind.AVAILABILITY,
                "Pipedrive dispatch checkpoint could not be recorded",
                Duration.ZERO);
    }

    private static MutationAttempt<UpsertedObject> completed(
            CRMObject object, boolean created, Receipt receipt) {
        return MutationAttempt.branch(
                "upserted", new UpsertedObject(object, created, null), receipt, null);
    }

    private static MutationAttempt<UpsertedObject> retry(
            FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(failure(kind, message), delay);
    }

    private static MutationAttempt<UpsertedObject> failed(
            String branch, FailureKind kind, String message, Receipt receipt) {
        return MutationAttempt.branch(branch, EMPTY, receipt, failure(kind, message));
    }

    private static MutationAttempt<UpsertedObject> uncertain(
            FailureKind kind, String message, Receipt receipt) {
        return MutationAttempt.uncertain(EMPTY, failure(kind, message), receipt);
    }

    private static Failure failure(FailureKind kind, String message) {
        return new Failure(kind, PipedriveClient.PROVIDER, OPERATION, message);
    }
}
