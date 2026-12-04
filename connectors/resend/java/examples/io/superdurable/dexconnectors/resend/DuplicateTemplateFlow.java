// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.LimitedWriteModels.*;
import io.superdurable.dexconnectors.resend.LimitedWriteSteps.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.TemplateReference;
import io.superdurable.dexconnectors.sdk.*;

/** Duplicate template in Resend. */
public final class DuplicateTemplateFlow implements Flow<DuplicateTemplateInput> {
    private final MutationStep<
                    DuplicateTemplateInput,
                    DuplicateTemplateInput,
                    TemplateReference,
                    DuplicateTemplateResult>
            action;
    private final ReturnTemplateReference complete = new ReturnTemplateReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public DuplicateTemplateFlow(Mutation<DuplicateTemplateInput, TemplateReference> operation) {
        action =
                new MutationStep<
                        DuplicateTemplateInput,
                        DuplicateTemplateInput,
                        TemplateReference,
                        DuplicateTemplateResult>(
                        LimitedWriteSteps.newDuplicateTemplateStep(
                                        "DuplicateTemplate",
                                        DuplicateTemplateInput.class,
                                        new StepAnnotations(
                                                "duplicate-template",
                                                "Resend",
                                                "Duplicate template in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("duplicated", ReturnTemplateReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDuplicateTemplate";
    }

    @Override
    public StepList<DuplicateTemplateInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:duplicate-template group-label:"Resend"
    // dex:explanation text:"Return the TemplateReference result."
    public static final class ReturnTemplateReference implements Step<DuplicateTemplateResult> {
        @Override
        public Class<DuplicateTemplateResult> getInputType() {
            return DuplicateTemplateResult.class;
        }

        @Override
        public StepDecision execute(Context context, DuplicateTemplateResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
