// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.TemplateReference;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.CreateTemplateInput;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.CreateTemplateResult;
import io.superdurable.dexconnectors.sdk.*;

/** Create template in Resend. */
public final class CreateTemplateFlow implements Flow<CreateTemplateInput> {
    private final MutationStep<
                    CreateTemplateInput,
                    CreateTemplateInput,
                    TemplateReference,
                    CreateTemplateResult>
            action;
    private final ReturnTemplateReference complete = new ReturnTemplateReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateTemplateFlow(Mutation<CreateTemplateInput, TemplateReference> operation) {
        action =
                new MutationStep<
                        CreateTemplateInput,
                        CreateTemplateInput,
                        TemplateReference,
                        CreateTemplateResult>(
                        ResourceCreationSteps.newCreateTemplateStep(
                                        "CreateTemplate",
                                        CreateTemplateInput.class,
                                        new StepAnnotations(
                                                "create-template",
                                                "Resend",
                                                "Create template in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnTemplateReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateTemplate";
    }

    @Override
    public StepList<CreateTemplateInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-template group-label:"Resend"
    // dex:explanation text:"Return the TemplateReference result."
    public static final class ReturnTemplateReference implements Step<CreateTemplateResult> {
        @Override
        public Class<CreateTemplateResult> getInputType() {
            return CreateTemplateResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateTemplateResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
