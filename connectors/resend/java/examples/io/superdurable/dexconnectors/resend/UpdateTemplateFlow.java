// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.TemplateReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update template in Resend. */
public final class UpdateTemplateFlow implements Flow<UpdateTemplateInput> {
    private final MutationStep<
                    UpdateTemplateInput,
                    UpdateTemplateInput,
                    TemplateReference,
                    UpdateTemplateResult>
            action;
    private final ReturnTemplateReference complete = new ReturnTemplateReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateTemplateFlow(Mutation<UpdateTemplateInput, TemplateReference> operation) {
        action =
                new MutationStep<
                        UpdateTemplateInput,
                        UpdateTemplateInput,
                        TemplateReference,
                        UpdateTemplateResult>(
                        ResourceUpdateSteps.newUpdateTemplateStep(
                                        "UpdateTemplate",
                                        UpdateTemplateInput.class,
                                        new StepAnnotations(
                                                "update-template",
                                                "Resend",
                                                "Update template in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnTemplateReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateTemplate";
    }

    @Override
    public StepList<UpdateTemplateInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-template group-label:"Resend"
    // dex:explanation text:"Return the TemplateReference result."
    public static final class ReturnTemplateReference implements Step<UpdateTemplateResult> {
        @Override
        public Class<UpdateTemplateResult> getInputType() {
            return UpdateTemplateResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateTemplateResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
