// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace a to-do list's name and description. */
public final class UpdateTodoListFlow implements Flow<UpdateTodoListInput> {
    private final MutationStep<UpdateTodoListInput, UpdateTodoListInput, TodoList, TodoListBranch>
            action;
    private final ReturnTodoList complete = new ReturnTodoList();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public UpdateTodoListFlow(Mutation<UpdateTodoListInput, TodoList> operation) {
        action =
                new MutationStep<
                        UpdateTodoListInput, UpdateTodoListInput, TodoList, TodoListBranch>(
                        ResourceSteps.newUpdateTodoListStep(
                                        "UpdateTodoList",
                                        UpdateTodoListInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Replace a to-do list's name and description."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("updated", ReturnTodoList.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampUpdateTodoList";
    }

    @Override
    public StepList<UpdateTodoListInput> getSteps() {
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
