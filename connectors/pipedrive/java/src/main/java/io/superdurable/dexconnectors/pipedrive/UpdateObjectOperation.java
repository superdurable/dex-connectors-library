// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import io.superdurable.dexconnectors.pipedrive.PipedriveClient.*;
import io.superdurable.dexconnectors.sdk.*;

import java.io.IOException;
import java.time.Duration;

final class UpdateObjectOperation implements Mutation<UpdateObjectInput, CRMObject> {
    private static final String OPERATION = "updateObject";
    private static final MutationDefinition DEFINITION =
            PipedriveClient.mutationDefinition(OPERATION);
    private final PipedriveClient client;

    UpdateObjectOperation(PipedriveClient client) {
        this.client = client;
    }

    @Override
    public MutationDefinition definition() {
        return DEFINITION;
    }

    @Override
    public String idempotencyKey(CallId call, UpdateObjectInput input) {
        return call.value();
    }

    @Override
    public MutationAttempt<CRMObject> invoke(Call call, UpdateObjectInput input)
            throws InterruptedException {
        byte[] body;
        String path;
        try {
            body = WriteFields.update(input);
            path = ReadRequest.get(new GetObjectInput(input.objectType, input.objectId));
        } catch (IOException | IllegalArgumentException invalid) {
            return failed(
                    "defect", FailureKind.VALIDATION, "Invalid Pipedrive update", Receipt.empty());
        }
        Access access;
        try {
            access = client.startSession(call);
        } catch (SessionFailure problem) {
            return problem.retry
                    ? retry(problem.kind, problem.getMessage(), Duration.ZERO)
                    : failed(problem.branch, problem.kind, problem.getMessage(), Receipt.empty());
        }
        Exchange reply = client.exchangeWithRenewal(call, access, "PATCH", path, body);
        Receipt receipt = PipedriveClient.receipt(call, input.objectId, reply, access);
        if (reply.readError == FailureKind.LOCAL_DEFECT)
            return failed("defect", reply.kind(), reply.message(), receipt);
        if (reply.shouldRetry()) return retry(reply.kind(), reply.message(), reply.retryDelay());
        if (reply.isDefiniteRefusal())
            return failed(
                    reply.status == 404 ? "notFound" : "providerRejected",
                    reply.kind(),
                    reply.message(),
                    receipt);
        if (!reply.isSuccess()) return retry(reply.kind(), reply.message(), reply.retryDelay());
        if (reply.readError == FailureKind.RESPONSE_TOO_LARGE)
            return retry(reply.kind(), reply.message(), Duration.ZERO);
        try {
            CRMObject record =
                    PipedriveRecords.get(
                            new GetObjectInput(input.objectType, input.objectId),
                            reply.document(access));
            return MutationAttempt.branch("updated", record, receipt, null);
        } catch (IOException | IllegalArgumentException invalid) {
            return retry(
                    FailureKind.PROTOCOL,
                    "Pipedrive returned an invalid updated record",
                    Duration.ZERO);
        }
    }

    private static MutationAttempt<CRMObject> retry(
            FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(
                new Failure(kind, PipedriveClient.PROVIDER, OPERATION, message), delay);
    }

    private static MutationAttempt<CRMObject> failed(
            String branch, FailureKind kind, String message, Receipt receipt) {
        return MutationAttempt.branch(
                branch,
                PipedriveClient.EMPTY_RECORD,
                receipt,
                new Failure(kind, PipedriveClient.PROVIDER, OPERATION, message));
    }
}
