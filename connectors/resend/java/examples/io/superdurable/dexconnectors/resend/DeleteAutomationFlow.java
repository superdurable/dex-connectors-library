// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete automation from Resend. */
public final class DeleteAutomationFlow implements Flow<DeleteAutomationInput> {
    private final MutationStep<
                    DeleteAutomationInput,
                    DeleteAutomationInput,
                    DeletedAutomation,
                    DeleteAutomationResult>
            deletion;
    private final ReturnDeletedAutomation complete = new ReturnDeletedAutomation();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteAutomationFlow(Mutation<DeleteAutomationInput, DeletedAutomation> operation) {
        deletion =
                new MutationStep<
                        DeleteAutomationInput,
                        DeleteAutomationInput,
                        DeletedAutomation,
                        DeleteAutomationResult>(
                        ResourceDeletionSteps.newDeleteAutomationStep(
                                        "DeleteAutomation",
                                        DeleteAutomationInput.class,
                                        new StepAnnotations(
                                                "delete-automation",
                                                "Resend",
                                                "Delete automation from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedAutomation.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteAutomation";
    }

    @Override
    public StepList<DeleteAutomationInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-automation group-label:"Resend"
    // dex:explanation text:"Return the DeletedAutomation result."
    public static final class ReturnDeletedAutomation implements Step<DeleteAutomationResult> {
        @Override
        public Class<DeleteAutomationResult> getInputType() {
            return DeleteAutomationResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteAutomationResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
