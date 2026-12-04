// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Close call. */
public final class DeleteCallFlow implements Flow<DeleteCallFlow.DeleteCallRequest> {
    /** Delete the selected Close call. */
    public static final class DeleteCallRequest {
        /** CallID identifies the call activity to remove. */
        public String callId;
    }

    private final MutationStep<DeleteCallRequest, DeleteCallInput, DeletedCall, DeleteCallResult>
            deletion;
    private final ReturnDeletedCall complete = new ReturnDeletedCall();

    /** Bind the Close deletion when the Worker registers this Flow. */
    public DeleteCallFlow(Mutation<DeleteCallInput, DeletedCall> operation) {
        deletion =
                new MutationStep<DeleteCallRequest, DeleteCallInput, DeletedCall, DeleteCallResult>(
                        CloseSteps.newDeleteCallStep(
                                        "DeleteCall",
                                        DeleteCallRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Delete the selected Close call."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new DeleteCallInput(input.callId))
                                .branch("deleted", ReturnDeletedCall.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseDeleteCall";
    }

    @Override
    public StepList<DeleteCallRequest> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnDeletedCall implements Step<DeleteCallResult> {
        @Override
        public Class<DeleteCallResult> getInputType() {
            return DeleteCallResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteCallResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
