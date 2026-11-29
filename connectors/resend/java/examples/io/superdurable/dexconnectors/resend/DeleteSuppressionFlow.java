// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete suppression from Resend. */
public final class DeleteSuppressionFlow implements Flow<DeleteSuppressionInput> {
    private final MutationStep<
                    DeleteSuppressionInput,
                    DeleteSuppressionInput,
                    DeletedSuppression,
                    DeleteSuppressionResult>
            deletion;
    private final ReturnDeletedSuppression complete = new ReturnDeletedSuppression();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteSuppressionFlow(Mutation<DeleteSuppressionInput, DeletedSuppression> operation) {
        deletion =
                new MutationStep<
                        DeleteSuppressionInput,
                        DeleteSuppressionInput,
                        DeletedSuppression,
                        DeleteSuppressionResult>(
                        ResourceDeletionSteps.newDeleteSuppressionStep(
                                        "DeleteSuppression",
                                        DeleteSuppressionInput.class,
                                        new StepAnnotations(
                                                "delete-suppression",
                                                "Resend",
                                                "Delete suppression from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedSuppression.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteSuppression";
    }

    @Override
    public StepList<DeleteSuppressionInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-suppression group-label:"Resend"
    // dex:explanation text:"Return the DeletedSuppression result."
    public static final class ReturnDeletedSuppression implements Step<DeleteSuppressionResult> {
        @Override
        public Class<DeleteSuppressionResult> getInputType() {
            return DeleteSuppressionResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteSuppressionResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
