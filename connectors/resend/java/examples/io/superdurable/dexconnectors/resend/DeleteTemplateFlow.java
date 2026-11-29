// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete template from Resend. */
public final class DeleteTemplateFlow implements Flow<DeleteTemplateInput> {
    private final MutationStep<
                    DeleteTemplateInput, DeleteTemplateInput, DeletedTemplate, DeleteTemplateResult>
            deletion;
    private final ReturnDeletedTemplate complete = new ReturnDeletedTemplate();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteTemplateFlow(Mutation<DeleteTemplateInput, DeletedTemplate> operation) {
        deletion =
                new MutationStep<
                        DeleteTemplateInput,
                        DeleteTemplateInput,
                        DeletedTemplate,
                        DeleteTemplateResult>(
                        ResourceDeletionSteps.newDeleteTemplateStep(
                                        "DeleteTemplate",
                                        DeleteTemplateInput.class,
                                        new StepAnnotations(
                                                "delete-template",
                                                "Resend",
                                                "Delete template from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedTemplate.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteTemplate";
    }

    @Override
    public StepList<DeleteTemplateInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-template group-label:"Resend"
    // dex:explanation text:"Return the DeletedTemplate result."
    public static final class ReturnDeletedTemplate implements Step<DeleteTemplateResult> {
        @Override
        public Class<DeleteTemplateResult> getInputType() {
            return DeleteTemplateResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteTemplateResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
