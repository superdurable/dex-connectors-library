// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Log a Close call. */
public final class LogCallFlow implements Flow<LogCallInput> {
    private final MutationStep<LogCallInput, LogCallInput, CallActivity, LogCallResult> write;
    private final ReturnCallActivity complete = new ReturnCallActivity();

    /** Bind the Close write when the Worker registers this Flow. */
    public LogCallFlow(Mutation<LogCallInput, CallActivity> operation) {
        write =
                new MutationStep<LogCallInput, LogCallInput, CallActivity, LogCallResult>(
                        CloseSteps.newLogCallStep(
                                        "LogCall",
                                        LogCallInput.class,
                                        new StepAnnotations("close", "Close", "Log a Close call."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("logged", ReturnCallActivity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseLogCall";
    }

    @Override
    public StepList<LogCallInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnCallActivity implements Step<LogCallResult> {
        @Override
        public Class<LogCallResult> getInputType() {
            return LogCallResult.class;
        }

        @Override
        public StepDecision execute(Context context, LogCallResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
