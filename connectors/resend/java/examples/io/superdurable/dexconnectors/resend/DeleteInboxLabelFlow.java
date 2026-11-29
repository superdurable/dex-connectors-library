// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete inbox label from Resend. */
public final class DeleteInboxLabelFlow implements Flow<DeleteInboxLabelInput> {
    private final MutationStep<
                    DeleteInboxLabelInput,
                    DeleteInboxLabelInput,
                    DeletedInboxLabel,
                    DeleteInboxLabelResult>
            deletion;
    private final ReturnDeletedInboxLabel complete = new ReturnDeletedInboxLabel();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteInboxLabelFlow(Mutation<DeleteInboxLabelInput, DeletedInboxLabel> operation) {
        deletion =
                new MutationStep<
                        DeleteInboxLabelInput,
                        DeleteInboxLabelInput,
                        DeletedInboxLabel,
                        DeleteInboxLabelResult>(
                        ResourceDeletionSteps.newDeleteInboxLabelStep(
                                        "DeleteInboxLabel",
                                        DeleteInboxLabelInput.class,
                                        new StepAnnotations(
                                                "delete-inbox-label",
                                                "Resend",
                                                "Delete inbox label from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedInboxLabel.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteInboxLabel";
    }

    @Override
    public StepList<DeleteInboxLabelInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-inbox-label group-label:"Resend"
    // dex:explanation text:"Return the DeletedInboxLabel result."
    public static final class ReturnDeletedInboxLabel implements Step<DeleteInboxLabelResult> {
        @Override
        public Class<DeleteInboxLabelResult> getInputType() {
            return DeleteInboxLabelResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteInboxLabelResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
