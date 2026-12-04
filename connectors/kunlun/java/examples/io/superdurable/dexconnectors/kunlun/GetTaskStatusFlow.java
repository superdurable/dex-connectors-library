// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kunlun;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.kunlun.GetTaskStatusFlow.TaskStatusRequest;
import io.superdurable.dexconnectors.kunlun.TaskStatusSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the status of an existing generation task. */
public final class GetTaskStatusFlow implements Flow<TaskStatusRequest> {
    /** Form input for this Mureka Flow. */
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

    /** Bind the Mureka query when the Worker registers this Flow. */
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
                                                "Mureka task status",
                                                "Read the status of an existing generation task."),
                                        operation,
                                        new ConnectionRef("kunlun", "kunlun"),
                                        input -> new GetTaskStatusInput(input.taskId))
                                .branch("found", ReturnGetTaskStatusOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaMurekaGetTaskStatus";
    }

    @Override
    public StepList<TaskStatusRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:tasks group-label:"Mureka task status"
    // dex:explanation text:"Return the Mureka result."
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
