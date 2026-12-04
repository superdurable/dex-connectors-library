// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace the selected Close call fields. */
public final class UpdateCallFlow implements Flow<UpdateCallInput> {
    private final MutationStep<UpdateCallInput, UpdateCallInput, CallActivity, UpdateCallResult>
            replacement;
    private final ReturnCallActivity complete = new ReturnCallActivity();

    /** Bind the Close replacement when the Worker registers this Flow. */
    public UpdateCallFlow(Mutation<UpdateCallInput, CallActivity> operation) {
        replacement =
                new MutationStep<UpdateCallInput, UpdateCallInput, CallActivity, UpdateCallResult>(
                        CloseSteps.newUpdateCallStep(
                                        "UpdateCall",
                                        UpdateCallInput.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Replace the selected Close call fields."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("updated", ReturnCallActivity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseUpdateCall";
    }

    @Override
    public StepList<UpdateCallInput> getSteps() {
        return StepList.startStep(replacement).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnCallActivity implements Step<UpdateCallResult> {
        @Override
        public Class<UpdateCallResult> getInputType() {
            return UpdateCallResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateCallResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
