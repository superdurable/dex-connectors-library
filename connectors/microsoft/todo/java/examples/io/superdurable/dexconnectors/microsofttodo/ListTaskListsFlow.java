// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.annotation.JsonAnyGetter;
import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;

/** List To Do task lists for the authorized account. */
public final class ListTaskListsFlow implements Flow<ListTaskListsFlow.Request> {
    private final Query<ListTaskListsInput, TaskListsPage> operation;

    /** Bind the Microsoft To Do query when registering the Flow. */
    public ListTaskListsFlow(Query<ListTaskListsInput, TaskListsPage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaMicrosoftTodoListTaskLists";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadListTaskListsStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Serialize this request as an empty JSON object. */
        @JsonAnyGetter
        public java.util.Map<String, Object> fields() {
            return java.util.Collections.emptyMap();
        }
    }

    // dex:group group-id:microsoft-todo group-label:"Microsoft To Do"
    // dex:explanation text:"List To Do task lists for the authorized account."
    public static final class ReadListTaskListsStep implements Step<Request> {
        private final Query<ListTaskListsInput, TaskListsPage> operation;

        ReadListTaskListsStep(Query<ListTaskListsInput, TaskListsPage> operation) {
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
            QueryResult<TaskListsPage> result = TodoExampleOperations.read(
                    context, operation, new ListTaskListsInput());
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("Microsoft To Do listTaskLists selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
