// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update the selected Harvest task. */
public final class UpdateTaskFlow implements Flow<UpdateTaskInput> {
    private final MutationStep<UpdateTaskInput, UpdateTaskInput, TaskRecord, UpdateTaskResult>
            update;
    private final ReturnUpdateTaskRecord complete = new ReturnUpdateTaskRecord();

    /** Bind the Harvest update when the Worker registers this Flow. */
    public UpdateTaskFlow(Mutation<UpdateTaskInput, TaskRecord> operation) {
        update =
                new MutationStep<UpdateTaskInput, UpdateTaskInput, TaskRecord, UpdateTaskResult>(
                        HarvestSteps.newUpdateTaskStep(
                                        "UpdateTask",
                                        UpdateTaskInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Update the selected Harvest task."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("updated", ReturnUpdateTaskRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestUpdateTask";
    }

    @Override
    public StepList<UpdateTaskInput> getSteps() {
        return StepList.startStep(update).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the updated record."
    public static final class ReturnUpdateTaskRecord implements Step<UpdateTaskResult> {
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
