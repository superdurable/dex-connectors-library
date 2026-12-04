// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.LimitedWriteModels.*;
import io.superdurable.dexconnectors.resend.LimitedWriteSteps.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.AutomationReference;
import io.superdurable.dexconnectors.sdk.*;

/** Duplicate automation in Resend. */
public final class DuplicateAutomationFlow implements Flow<DuplicateAutomationInput> {
    private final MutationStep<
                    DuplicateAutomationInput,
                    DuplicateAutomationInput,
                    AutomationReference,
                    DuplicateAutomationResult>
            action;
    private final ReturnAutomationReference complete = new ReturnAutomationReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public DuplicateAutomationFlow(
            Mutation<DuplicateAutomationInput, AutomationReference> operation) {
        action =
                new MutationStep<
                        DuplicateAutomationInput,
                        DuplicateAutomationInput,
                        AutomationReference,
                        DuplicateAutomationResult>(
                        LimitedWriteSteps.newDuplicateAutomationStep(
                                        "DuplicateAutomation",
                                        DuplicateAutomationInput.class,
                                        new StepAnnotations(
                                                "duplicate-automation",
                                                "Resend",
                                                "Duplicate automation in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("duplicated", ReturnAutomationReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDuplicateAutomation";
    }

    @Override
    public StepList<DuplicateAutomationInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:duplicate-automation group-label:"Resend"
    // dex:explanation text:"Return the AutomationReference result."
    public static final class ReturnAutomationReference implements Step<DuplicateAutomationResult> {
        @Override
        public Class<DuplicateAutomationResult> getInputType() {
            return DuplicateAutomationResult.class;
        }

        @Override
        public StepDecision execute(Context context, DuplicateAutomationResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
