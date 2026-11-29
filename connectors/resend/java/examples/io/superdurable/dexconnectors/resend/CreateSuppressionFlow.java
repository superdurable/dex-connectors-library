// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.CreateSuppressionInput;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.SuppressionReference;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.CreateSuppressionResult;
import io.superdurable.dexconnectors.sdk.*;

/** Create suppression in Resend. */
public final class CreateSuppressionFlow implements Flow<CreateSuppressionInput> {
    private final MutationStep<
                    CreateSuppressionInput,
                    CreateSuppressionInput,
                    SuppressionReference,
                    CreateSuppressionResult>
            action;
    private final ReturnSuppressionReference complete = new ReturnSuppressionReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateSuppressionFlow(Mutation<CreateSuppressionInput, SuppressionReference> operation) {
        action =
                new MutationStep<
                        CreateSuppressionInput,
                        CreateSuppressionInput,
                        SuppressionReference,
                        CreateSuppressionResult>(
                        ResourceCreationSteps.newCreateSuppressionStep(
                                        "CreateSuppression",
                                        CreateSuppressionInput.class,
                                        new StepAnnotations(
                                                "create-suppression",
                                                "Resend",
                                                "Create suppression in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnSuppressionReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateSuppression";
    }

    @Override
    public StepList<CreateSuppressionInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-suppression group-label:"Resend"
    // dex:explanation text:"Return the SuppressionReference result."
    public static final class ReturnSuppressionReference implements Step<CreateSuppressionResult> {
        @Override
        public Class<CreateSuppressionResult> getInputType() {
            return CreateSuppressionResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateSuppressionResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
