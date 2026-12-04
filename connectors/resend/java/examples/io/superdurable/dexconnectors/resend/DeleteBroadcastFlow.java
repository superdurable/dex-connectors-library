// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete broadcast from Resend. */
public final class DeleteBroadcastFlow implements Flow<DeleteBroadcastInput> {
    private final MutationStep<
                    DeleteBroadcastInput,
                    DeleteBroadcastInput,
                    DeletedBroadcast,
                    DeleteBroadcastResult>
            deletion;
    private final ReturnDeletedBroadcast complete = new ReturnDeletedBroadcast();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteBroadcastFlow(Mutation<DeleteBroadcastInput, DeletedBroadcast> operation) {
        deletion =
                new MutationStep<
                        DeleteBroadcastInput,
                        DeleteBroadcastInput,
                        DeletedBroadcast,
                        DeleteBroadcastResult>(
                        ResourceDeletionSteps.newDeleteBroadcastStep(
                                        "DeleteBroadcast",
                                        DeleteBroadcastInput.class,
                                        new StepAnnotations(
                                                "delete-broadcast",
                                                "Resend",
                                                "Delete broadcast from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedBroadcast.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteBroadcast";
    }

    @Override
    public StepList<DeleteBroadcastInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-broadcast group-label:"Resend"
    // dex:explanation text:"Return the DeletedBroadcast result."
    public static final class ReturnDeletedBroadcast implements Step<DeleteBroadcastResult> {
        @Override
        public Class<DeleteBroadcastResult> getInputType() {
            return DeleteBroadcastResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteBroadcastResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
