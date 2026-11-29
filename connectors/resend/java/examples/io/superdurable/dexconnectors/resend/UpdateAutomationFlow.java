// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update automation in Resend. */
public final class UpdateAutomationFlow implements Flow<UpdateAutomationInput> {
    private final MutationStep<
                    UpdateAutomationInput,
                    UpdateAutomationInput,
                    AutomationReference,
                    UpdateAutomationResult>
            action;
    private final ReturnAutomationReference complete = new ReturnAutomationReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateAutomationFlow(Mutation<UpdateAutomationInput, AutomationReference> operation) {
        action =
                new MutationStep<
                        UpdateAutomationInput,
                        UpdateAutomationInput,
                        AutomationReference,
                        UpdateAutomationResult>(
                        ResourceUpdateSteps.newUpdateAutomationStep(
                                        "UpdateAutomation",
                                        UpdateAutomationInput.class,
                                        new StepAnnotations(
                                                "update-automation",
                                                "Resend",
                                                "Update automation in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnAutomationReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateAutomation";
    }

    @Override
    public StepList<UpdateAutomationInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-automation group-label:"Resend"
    // dex:explanation text:"Return the AutomationReference result."
    public static final class ReturnAutomationReference implements Step<UpdateAutomationResult> {
        @Override
        public Class<UpdateAutomationResult> getInputType() {
            return UpdateAutomationResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateAutomationResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
