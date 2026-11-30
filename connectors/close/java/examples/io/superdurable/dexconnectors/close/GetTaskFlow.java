// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected task from Close. */
public final class GetTaskFlow implements Flow<GetTaskFlow.GetTaskRequest> {
    /** Read the selected task from Close. */
    public static final class GetTaskRequest {
        /** TaskID is the Close task_ identifier. */
        public String taskId;
    }

    private final QueryStep<GetTaskRequest, GetTaskInput, Task, GetTaskResult> query;
    private final ReturnTask complete = new ReturnTask();

    /** Bind the Close query when the Worker registers this Flow. */
    public GetTaskFlow(Query<GetTaskInput, Task> operation) {
        query =
                new QueryStep<GetTaskRequest, GetTaskInput, Task, GetTaskResult>(
                        CloseSteps.newGetTaskStep(
                                        "GetTask",
                                        GetTaskRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read the selected task from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new GetTaskInput(input.taskId))
                                .branch("found", ReturnTask.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseGetTask";
    }

    @Override
    public StepList<GetTaskRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnTask implements Step<GetTaskResult> {
        @Override
        public Class<GetTaskResult> getInputType() {
            return GetTaskResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTaskResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
