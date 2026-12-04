// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected to-do list. */
public final class GetTodoListFlow implements Flow<GetTodoListInput> {
    private final QueryStep<GetTodoListInput, GetTodoListInput, TodoList, TodoListResult> query;
    private final ReturnTodoList complete = new ReturnTodoList();

    /** Bind the Basecamp query when the Worker registers this Flow. */
    public GetTodoListFlow(Query<GetTodoListInput, TodoList> operation) {
        query =
                new QueryStep<GetTodoListInput, GetTodoListInput, TodoList, TodoListResult>(
                        ResourceSteps.newGetTodoListStep(
                                        "GetTodoList",
                                        GetTodoListInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Read the selected to-do list."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("found", ReturnTodoList.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampGetTodoList";
    }

    @Override
    public StepList<GetTodoListInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnTodoList implements Step<TodoListResult> {
        @Override
        public Class<TodoListResult> getInputType() {
            return TodoListResult.class;
        }

        @Override
        public StepDecision execute(Context context, TodoListResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
