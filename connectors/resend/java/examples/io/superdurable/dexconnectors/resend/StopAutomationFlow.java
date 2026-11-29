// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.*;
import io.superdurable.dexconnectors.resend.ResourceActionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Stop automation from Resend. */
public final class StopAutomationFlow implements Flow<StopAutomationInput> {
    private final MutationStep<
                    StopAutomationInput,
                    StopAutomationInput,
                    AutomationStatus,
                    StopAutomationResult>
            action;
    private final ReturnAutomationStatus complete = new ReturnAutomationStatus();

    /** Bind the Resend action when the Worker registers this Flow. */
    public StopAutomationFlow(Mutation<StopAutomationInput, AutomationStatus> operation) {
        action =
                new MutationStep<
                        StopAutomationInput,
                        StopAutomationInput,
                        AutomationStatus,
                        StopAutomationResult>(
                        ResourceActionSteps.newStopAutomationStep(
                                        "StopAutomation",
                                        StopAutomationInput.class,
                                        new StepAnnotations(
                                                "stop-automation",
                                                "Resend",
                                                "Stop automation from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("stopped", ReturnAutomationStatus.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendStopAutomation";
    }

    @Override
    public StepList<StopAutomationInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:stop-automation group-label:"Resend"
    // dex:explanation text:"Return the AutomationStatus result."
    public static final class ReturnAutomationStatus implements Step<StopAutomationResult> {
        @Override
        public Class<StopAutomationResult> getInputType() {
            return StopAutomationResult.class;
        }

        @Override
        public StepDecision execute(Context context, StopAutomationResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
