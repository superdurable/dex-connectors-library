// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete inbox thread from Resend. */
public final class DeleteInboxThreadFlow implements Flow<DeleteInboxThreadInput> {
    private final MutationStep<
                    DeleteInboxThreadInput,
                    DeleteInboxThreadInput,
                    DeletedInboxThread,
                    DeleteInboxThreadResult>
            deletion;
    private final ReturnDeletedInboxThread complete = new ReturnDeletedInboxThread();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteInboxThreadFlow(Mutation<DeleteInboxThreadInput, DeletedInboxThread> operation) {
        deletion =
                new MutationStep<
                        DeleteInboxThreadInput,
                        DeleteInboxThreadInput,
                        DeletedInboxThread,
                        DeleteInboxThreadResult>(
                        ResourceDeletionSteps.newDeleteInboxThreadStep(
                                        "DeleteInboxThread",
                                        DeleteInboxThreadInput.class,
                                        new StepAnnotations(
                                                "delete-inbox-thread",
                                                "Resend",
                                                "Delete inbox thread from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedInboxThread.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteInboxThread";
    }

    @Override
    public StepList<DeleteInboxThreadInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-inbox-thread group-label:"Resend"
    // dex:explanation text:"Return the DeletedInboxThread result."
    public static final class ReturnDeletedInboxThread implements Step<DeleteInboxThreadResult> {
        @Override
        public Class<DeleteInboxThreadResult> getInputType() {
            return DeleteInboxThreadResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteInboxThreadResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
