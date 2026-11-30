// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Close task. */
public final class DeleteTaskFlow implements Flow<DeleteTaskFlow.DeleteTaskRequest> {
    /** Delete the selected Close task. */
    public static final class DeleteTaskRequest {
        /** TaskID identifies the task to remove. */
        public String taskId;
    }

    private final MutationStep<DeleteTaskRequest, DeleteTaskInput, DeletedTask, DeleteTaskResult>
            deletion;
    private final ReturnDeletedTask complete = new ReturnDeletedTask();

    /** Bind the Close deletion when the Worker registers this Flow. */
    public DeleteTaskFlow(Mutation<DeleteTaskInput, DeletedTask> operation) {
        deletion =
                new MutationStep<DeleteTaskRequest, DeleteTaskInput, DeletedTask, DeleteTaskResult>(
                        CloseSteps.newDeleteTaskStep(
                                        "DeleteTask",
                                        DeleteTaskRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Delete the selected Close task."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new DeleteTaskInput(input.taskId))
                                .branch("deleted", ReturnDeletedTask.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseDeleteTask";
    }

    @Override
    public StepList<DeleteTaskRequest> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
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
