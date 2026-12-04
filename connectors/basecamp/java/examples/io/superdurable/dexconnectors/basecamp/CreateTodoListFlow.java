// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a to-do list in a to-do set. */
public final class CreateTodoListFlow implements Flow<CreateTodoListInput> {
    private final MutationStep<CreateTodoListInput, CreateTodoListInput, TodoList, TodoListBranch>
            action;
    private final ReturnTodoList complete = new ReturnTodoList();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public CreateTodoListFlow(Mutation<CreateTodoListInput, TodoList> operation) {
        action =
                new MutationStep<
                        CreateTodoListInput, CreateTodoListInput, TodoList, TodoListBranch>(
                        ResourceSteps.newCreateTodoListStep(
                                        "CreateTodoList",
                                        CreateTodoListInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Create a to-do list in a to-do set."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("created", ReturnTodoList.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampCreateTodoList";
    }

    @Override
    public StepList<CreateTodoListInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the acknowledged change to the caller."
    public static final class ReturnTodoList implements Step<TodoListBranch> {
        @Override
        public Class<TodoListBranch> getInputType() {
            return TodoListBranch.class;
        }

        @Override
        public StepDecision execute(Context context, TodoListBranch result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
