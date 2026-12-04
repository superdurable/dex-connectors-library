// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shengshu;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.shengshu.GetTaskStatusFlow.TaskStatusRequest;
import io.superdurable.dexconnectors.shengshu.TaskStatusSteps.*;

/** Read the status of an existing generation task. */
public final class GetTaskStatusFlow implements Flow<TaskStatusRequest> {
    /** Form input for this Vidu Flow. */
    public static final class TaskStatusRequest {
        /** Identifier returned by task creation. */
        public String taskId;

        /** Create a request for Dex Web. */
        public TaskStatusRequest() {}

        /** Select the task status to read. */
        public TaskStatusRequest(String taskId) {
            this.taskId = taskId;
        }
    }

    private final QueryStep<
                    TaskStatusRequest, GetTaskStatusInput, GetTaskStatusOutput, GetTaskStatusResult>
            query;
    private final ReturnGetTaskStatusOutput complete = new ReturnGetTaskStatusOutput();

    /** Bind the Vidu query when the Worker registers this Flow. */
    public GetTaskStatusFlow(Query<GetTaskStatusInput, GetTaskStatusOutput> operation) {
        query =
                new QueryStep<
                        TaskStatusRequest,
                        GetTaskStatusInput,
                        GetTaskStatusOutput,
                        GetTaskStatusResult>(
                        TaskStatusSteps.newGetTaskStatusStep(
                                        "GetTaskStatus",
                                        TaskStatusRequest.class,
                                        new StepAnnotations(
                                                "tasks",
                                                "Vidu task status",
                                                "Read the status of an existing generation task."),
                                        operation,
                                        new ConnectionRef("shengshu", "shengshu"),
                                        input -> new GetTaskStatusInput(input.taskId))
                                .branch("found", ReturnGetTaskStatusOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaViduGetTaskStatus";
    }

    @Override
    public StepList<TaskStatusRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:tasks group-label:"Vidu task status"
    // dex:explanation text:"Return the Vidu result."
    public static final class ReturnGetTaskStatusOutput implements Step<GetTaskStatusResult> {
        @Override
        public Class<GetTaskStatusResult> getInputType() {
            return GetTaskStatusResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTaskStatusResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
