// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Close task. */
public final class CreateTaskFlow implements Flow<CreateTaskInput> {
    private final MutationStep<CreateTaskInput, CreateTaskInput, Task, CreateTaskResult> write;
    private final ReturnTask complete = new ReturnTask();

    /** Bind the Close write when the Worker registers this Flow. */
    public CreateTaskFlow(Mutation<CreateTaskInput, Task> operation) {
        write =
                new MutationStep<CreateTaskInput, CreateTaskInput, Task, CreateTaskResult>(
                        CloseSteps.newCreateTaskStep(
                                        "CreateTask",
                                        CreateTaskInput.class,
                                        new StepAnnotations(
                                                "close", "Close", "Create a Close task."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("created", ReturnTask.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseCreateTask";
    }

    @Override
    public StepList<CreateTaskInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnTask implements Step<CreateTaskResult> {
        @Override
        public Class<CreateTaskResult> getInputType() {
            return CreateTaskResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateTaskResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
