// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a to-do and its people and dates. */
public final class GetTodoFlow implements Flow<GetTodoInput> {
    private final QueryStep<GetTodoInput, GetTodoInput, Todo, TodoResult> query;
    private final ReturnTodo complete = new ReturnTodo();

    /** Bind the Basecamp query when the Worker registers this Flow. */
    public GetTodoFlow(Query<GetTodoInput, Todo> operation) {
        query =
                new QueryStep<GetTodoInput, GetTodoInput, Todo, TodoResult>(
                        ResourceSteps.newGetTodoStep(
                                        "GetTodo",
                                        GetTodoInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Read a to-do and its people and dates."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("found", ReturnTodo.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampGetTodo";
    }

    @Override
    public StepList<GetTodoInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnTodo implements Step<TodoResult> {
        @Override
        public Class<TodoResult> getInputType() {
            return TodoResult.class;
        }

        @Override
        public StepDecision execute(Context context, TodoResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
