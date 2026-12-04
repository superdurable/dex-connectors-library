// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace the selected Close task fields. */
public final class UpdateTaskFlow implements Flow<UpdateTaskInput> {
    private final MutationStep<UpdateTaskInput, UpdateTaskInput, Task, UpdateTaskResult>
            replacement;
    private final ReturnTask complete = new ReturnTask();

    /** Bind the Close replacement when the Worker registers this Flow. */
    public UpdateTaskFlow(Mutation<UpdateTaskInput, Task> operation) {
        replacement =
                new MutationStep<UpdateTaskInput, UpdateTaskInput, Task, UpdateTaskResult>(
                        CloseSteps.newUpdateTaskStep(
                                        "UpdateTask",
                                        UpdateTaskInput.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Replace the selected Close task fields."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("updated", ReturnTask.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseUpdateTask";
    }

    @Override
    public StepList<UpdateTaskInput> getSteps() {
        return StepList.startStep(replacement).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnTask implements Step<UpdateTaskResult> {
        @Override
        public Class<UpdateTaskResult> getInputType() {
            return UpdateTaskResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateTaskResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
