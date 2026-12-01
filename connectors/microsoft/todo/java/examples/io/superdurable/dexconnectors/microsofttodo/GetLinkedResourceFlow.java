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

/** Read one linked resource by its Graph IDs. */
public final class GetLinkedResourceFlow implements Flow<GetLinkedResourceFlow.Request> {
    private final Query<GetLinkedResourceInput, LinkedResource> operation;

    /** Bind the Microsoft To Do query when registering the Flow. */
    public GetLinkedResourceFlow(Query<GetLinkedResourceInput, LinkedResource> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaMicrosoftTodoGetLinkedResource";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadGetLinkedResourceStep(operation));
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
        /** Stable non-secret Graph ID. */
        public String resourceId;
    }

    // dex:group group-id:microsoft-todo group-label:"Microsoft To Do"
    // dex:explanation text:"Read one linked resource by its Graph IDs."
    public static final class ReadGetLinkedResourceStep implements Step<Request> {
        private final Query<GetLinkedResourceInput, LinkedResource> operation;

        ReadGetLinkedResourceStep(Query<GetLinkedResourceInput, LinkedResource> operation) {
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
            QueryResult<LinkedResource> result = TodoExampleOperations.read(
                    context, operation, new GetLinkedResourceInput(input.listId, input.taskId, input.resourceId));
            if (!"retrieved".equals(result.getBranch())) {
                return StepDecision.forceFail("Microsoft To Do getLinkedResource selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
