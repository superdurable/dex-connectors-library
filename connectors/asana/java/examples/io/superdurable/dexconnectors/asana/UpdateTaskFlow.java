// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.asana.AsanaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Move the task to the section, then set its fields. */
public final class UpdateTaskFlow implements Flow<UpdateTaskInput> {
    private final MutationStep<UpdateTaskInput, UpdateTaskInput, UpdateTaskOutput, UpdateTaskResult>
            update;
    private final ReturnUpdatedTask complete = new ReturnUpdatedTask();

    /** Bind the Asana update when the Worker registers this Flow. */
    public UpdateTaskFlow(Mutation<UpdateTaskInput, UpdateTaskOutput> operation) {
        update =
                new MutationStep<
                        UpdateTaskInput, UpdateTaskInput, UpdateTaskOutput, UpdateTaskResult>(
                        AsanaSteps.newUpdateTaskStep(
                                        "UpdateTask",
                                        UpdateTaskInput.class,
                                        new StepAnnotations(
                                                "asana",
                                                "Asana",
                                                "Move the task to the section, then set its"
                                                    + " fields."),
                                        operation,
                                        new ConnectionRef("asana", "asana"),
                                        input -> input)
                                .branch("updated", ReturnUpdatedTask.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAsanaUpdateTask";
    }

    @Override
    public StepList<UpdateTaskInput> getSteps() {
        return StepList.startStep(update).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:asana group-label:"Asana"
    // dex:explanation text:"Return the updateTask result."
    public static final class ReturnUpdatedTask implements Step<UpdateTaskResult> {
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
