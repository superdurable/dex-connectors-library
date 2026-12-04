// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete inbox from Resend. */
public final class DeleteInboxFlow implements Flow<DeleteInboxInput> {
    private final MutationStep<DeleteInboxInput, DeleteInboxInput, DeletedInbox, DeleteInboxResult>
            deletion;
    private final ReturnDeletedInbox complete = new ReturnDeletedInbox();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteInboxFlow(Mutation<DeleteInboxInput, DeletedInbox> operation) {
        deletion =
                new MutationStep<
                        DeleteInboxInput, DeleteInboxInput, DeletedInbox, DeleteInboxResult>(
                        ResourceDeletionSteps.newDeleteInboxStep(
                                        "DeleteInbox",
                                        DeleteInboxInput.class,
                                        new StepAnnotations(
                                                "delete-inbox",
                                                "Resend",
                                                "Delete inbox from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedInbox.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteInbox";
    }

    @Override
    public StepList<DeleteInboxInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-inbox group-label:"Resend"
    // dex:explanation text:"Return the DeletedInbox result."
    public static final class ReturnDeletedInbox implements Step<DeleteInboxResult> {
        @Override
        public Class<DeleteInboxResult> getInputType() {
            return DeleteInboxResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteInboxResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
