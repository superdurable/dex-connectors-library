// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a to-do in a list. */
public final class CreateTodoFlow implements Flow<CreateTodoInput> {
    private final MutationStep<CreateTodoInput, CreateTodoInput, Todo, TodoBranch> action;
    private final ReturnTodo complete = new ReturnTodo();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public CreateTodoFlow(Mutation<CreateTodoInput, Todo> operation) {
        action =
                new MutationStep<CreateTodoInput, CreateTodoInput, Todo, TodoBranch>(
                        ResourceSteps.newCreateTodoStep(
                                        "CreateTodo",
                                        CreateTodoInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Create a to-do in a list."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("created", ReturnTodo.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampCreateTodo";
    }

    @Override
    public StepList<CreateTodoInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the acknowledged change to the caller."
    public static final class ReturnTodo implements Step<TodoBranch> {
        @Override
        public Class<TodoBranch> getInputType() {
            return TodoBranch.class;
        }

        @Override
        public StepDecision execute(Context context, TodoBranch result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
