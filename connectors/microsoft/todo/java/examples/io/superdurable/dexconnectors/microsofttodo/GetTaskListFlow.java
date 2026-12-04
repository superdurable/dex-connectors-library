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

/** Read one To Do task list by its Graph ID. */
public final class GetTaskListFlow implements Flow<GetTaskListFlow.Request> {
    private final Query<GetTaskListInput, TaskList> operation;

    /** Bind the Microsoft To Do query when registering the Flow. */
    public GetTaskListFlow(Query<GetTaskListInput, TaskList> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaMicrosoftTodoGetTaskList";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadGetTaskListStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Stable non-secret Graph ID. */
        public String listId;
    }

    // dex:group group-id:microsoft-todo group-label:"Microsoft To Do"
    // dex:explanation text:"Read one To Do task list by its Graph ID."
    public static final class ReadGetTaskListStep implements Step<Request> {
        private final Query<GetTaskListInput, TaskList> operation;

        ReadGetTaskListStep(Query<GetTaskListInput, TaskList> operation) {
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
            QueryResult<TaskList> result = TodoExampleOperations.read(
                    context, operation, new GetTaskListInput(input.listId));
            if (!"retrieved".equals(result.getBranch())) {
                return StepDecision.forceFail("Microsoft To Do getTaskList selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
