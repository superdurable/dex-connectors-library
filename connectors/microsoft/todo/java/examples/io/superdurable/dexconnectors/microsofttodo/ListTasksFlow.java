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

/** List tasks in the selected To Do list. */
public final class ListTasksFlow implements Flow<ListTasksFlow.Request> {
    private final Query<ListTasksInput, TasksPage> operation;

    /** Bind the Microsoft To Do query when registering the Flow. */
    public ListTasksFlow(Query<ListTasksInput, TasksPage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaMicrosoftTodoListTasks";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadListTasksStep(operation));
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
    // dex:explanation text:"List tasks in the selected To Do list."
    public static final class ReadListTasksStep implements Step<Request> {
        private final Query<ListTasksInput, TasksPage> operation;

        ReadListTasksStep(Query<ListTasksInput, TasksPage> operation) {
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
            QueryResult<TasksPage> result = TodoExampleOperations.read(
                    context, operation, new ListTasksInput(input.listId));
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("Microsoft To Do listTasks selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
