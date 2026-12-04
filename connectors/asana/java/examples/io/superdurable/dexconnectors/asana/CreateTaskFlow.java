// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.asana.AsanaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create the task and return its confirmed identity. */
public final class CreateTaskFlow implements Flow<CreateTaskInput> {
    private final MutationStep<CreateTaskInput, CreateTaskInput, CreateTaskOutput, CreateTaskResult>
            write;
    private final ReturnCreatedTask complete = new ReturnCreatedTask();

    /** Bind the Asana createTask mutation when the Worker registers this Flow. */
    public CreateTaskFlow(Mutation<CreateTaskInput, CreateTaskOutput> operation) {
        write =
                new MutationStep<
                        CreateTaskInput, CreateTaskInput, CreateTaskOutput, CreateTaskResult>(
                        AsanaSteps.newCreateTaskStep(
                                        "CreateTask",
                                        CreateTaskInput.class,
                                        new StepAnnotations(
                                                "asana",
                                                "Asana",
                                                "Create the task and return its confirmed"
                                                    + " identity."),
                                        operation,
                                        new ConnectionRef("asana", "asana"),
                                        input -> input)
                                .branch("created", ReturnCreatedTask.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAsanaCreateTask";
    }

    @Override
    public StepList<CreateTaskInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:asana group-label:"Asana"
    // dex:explanation text:"Return the createTask result."
    public static final class ReturnCreatedTask implements Step<CreateTaskResult> {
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
