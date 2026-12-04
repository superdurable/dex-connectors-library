// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.CreateAutomationInput;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.CreateAutomationResult;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.AutomationReference;
import io.superdurable.dexconnectors.sdk.*;

/** Create automation in Resend. */
public final class CreateAutomationFlow implements Flow<CreateAutomationInput> {
    private final MutationStep<
                    CreateAutomationInput,
                    CreateAutomationInput,
                    AutomationReference,
                    CreateAutomationResult>
            action;
    private final ReturnAutomationReference complete = new ReturnAutomationReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateAutomationFlow(Mutation<CreateAutomationInput, AutomationReference> operation) {
        action =
                new MutationStep<
                        CreateAutomationInput,
                        CreateAutomationInput,
                        AutomationReference,
                        CreateAutomationResult>(
                        ResourceCreationSteps.newCreateAutomationStep(
                                        "CreateAutomation",
                                        CreateAutomationInput.class,
                                        new StepAnnotations(
                                                "create-automation",
                                                "Resend",
                                                "Create automation in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnAutomationReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateAutomation";
    }

    @Override
    public StepList<CreateAutomationInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-automation group-label:"Resend"
    // dex:explanation text:"Return the AutomationReference result."
    public static final class ReturnAutomationReference implements Step<CreateAutomationResult> {
        @Override
        public Class<CreateAutomationResult> getInputType() {
            return CreateAutomationResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateAutomationResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
