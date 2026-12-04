// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace the selected Close SMS draft fields. */
public final class UpdateSMSDraftFlow implements Flow<UpdateSMSDraftInput> {
    private final MutationStep<
                    UpdateSMSDraftInput, UpdateSMSDraftInput, SMSActivity, UpdateSMSDraftResult>
            replacement;
    private final ReturnSMSActivity complete = new ReturnSMSActivity();

    /** Bind the Close replacement when the Worker registers this Flow. */
    public UpdateSMSDraftFlow(Mutation<UpdateSMSDraftInput, SMSActivity> operation) {
        replacement =
                new MutationStep<
                        UpdateSMSDraftInput,
                        UpdateSMSDraftInput,
                        SMSActivity,
                        UpdateSMSDraftResult>(
                        CloseSteps.newUpdateSMSDraftStep(
                                        "UpdateSMSDraft",
                                        UpdateSMSDraftInput.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Replace the selected Close SMS draft fields."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("updated", ReturnSMSActivity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseUpdateSMSDraft";
    }

    @Override
    public StepList<UpdateSMSDraftInput> getSteps() {
        return StepList.startStep(replacement).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnSMSActivity implements Step<UpdateSMSDraftResult> {
        @Override
        public Class<UpdateSMSDraftResult> getInputType() {
            return UpdateSMSDraftResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateSMSDraftResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
