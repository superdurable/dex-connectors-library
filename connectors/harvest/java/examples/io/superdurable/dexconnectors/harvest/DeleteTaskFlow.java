// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Harvest task. */
public final class DeleteTaskFlow implements Flow<DeleteTaskInput> {
    private final MutationStep<DeleteTaskInput, DeleteTaskInput, DeletedTask, DeleteTaskResult>
            deletion;
    private final ReturnDeletedTask complete = new ReturnDeletedTask();

    /** Bind the Harvest deletion when the Worker registers this Flow. */
    public DeleteTaskFlow(Mutation<DeleteTaskInput, DeletedTask> operation) {
        deletion =
                new MutationStep<DeleteTaskInput, DeleteTaskInput, DeletedTask, DeleteTaskResult>(
                        HarvestSteps.newDeleteTaskStep(
                                        "DeleteTask",
                                        DeleteTaskInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Delete the selected Harvest task."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedTask.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestDeleteTask";
    }

    @Override
    public StepList<DeleteTaskInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the deleted resource ID."
    public static final class ReturnDeletedTask implements Step<DeleteTaskResult> {
        @Override
        public Class<DeleteTaskResult> getInputType() {
            return DeleteTaskResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteTaskResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
