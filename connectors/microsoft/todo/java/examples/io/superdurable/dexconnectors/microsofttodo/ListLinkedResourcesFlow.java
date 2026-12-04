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

/** List linked resources on the selected To Do task. */
public final class ListLinkedResourcesFlow implements Flow<ListLinkedResourcesFlow.Request> {
    private final Query<ListLinkedResourcesInput, LinkedResourcesPage> operation;

    /** Bind the Microsoft To Do query when registering the Flow. */
    public ListLinkedResourcesFlow(Query<ListLinkedResourcesInput, LinkedResourcesPage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaMicrosoftTodoListLinkedResources";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadListLinkedResourcesStep(operation));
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
    // dex:explanation text:"List linked resources on the selected To Do task."
    public static final class ReadListLinkedResourcesStep implements Step<Request> {
        private final Query<ListLinkedResourcesInput, LinkedResourcesPage> operation;

        ReadListLinkedResourcesStep(Query<ListLinkedResourcesInput, LinkedResourcesPage> operation) {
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
            QueryResult<LinkedResourcesPage> result = TodoExampleOperations.read(
                    context, operation, new ListLinkedResourcesInput(input.listId, input.taskId));
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("Microsoft To Do listLinkedResources selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
