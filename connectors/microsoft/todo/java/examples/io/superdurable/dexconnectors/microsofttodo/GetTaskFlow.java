// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;

/** Read one To Do task by its list and task IDs. */
public final class GetTaskFlow implements Flow<GetTaskFlow.Request> {
    private final Query<GetTaskInput, Task> operation;

    /** Bind the Microsoft To Do query when registering the Flow. */
    public GetTaskFlow(Query<GetTaskInput, Task> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaMicrosoftTodoGetTask";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadGetTaskStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Stable non-secret Graph ID. */
        public String listId;
        /** Stable non-secret Graph ID. */
        public String taskId;
    }

    // dex:group group-id:microsoft-todo group-label:"Microsoft To Do"
    // dex:explanation text:"Read one To Do task by its list and task IDs."
    public static final class ReadGetTaskStep implements Step<Request> {
        private final Query<GetTaskInput, Task> operation;

        ReadGetTaskStep(Query<GetTaskInput, Task> operation) {
            this.operation = operation;
        }

        @Override
        public Class<Request> getInputType() {
            return Request.class;
        }

        @Override
        public StepOptions getStepOptions() {
            return TodoExampleOperations.stepOptions(operation.definition().getStepDefaults());
        }

        @Override
        public StepDecision execute(Context context, Request input) {
            QueryResult<Task> result = TodoExampleOperations.read(
                    context, operation, new GetTaskInput(input.listId, input.taskId));
            if (!"retrieved".equals(result.getBranch())) {
                return StepDecision.forceFail("Microsoft To Do getTask selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
