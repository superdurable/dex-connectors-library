// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace all editable to-do fields. */
public final class UpdateTodoFlow implements Flow<UpdateTodoInput> {
    private final MutationStep<UpdateTodoInput, UpdateTodoInput, Todo, TodoBranch> action;
    private final ReturnTodo complete = new ReturnTodo();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public UpdateTodoFlow(Mutation<UpdateTodoInput, Todo> operation) {
        action =
                new MutationStep<UpdateTodoInput, UpdateTodoInput, Todo, TodoBranch>(
                        ResourceSteps.newUpdateTodoStep(
                                        "UpdateTodo",
                                        UpdateTodoInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Replace all editable to-do fields."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("updated", ReturnTodo.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampUpdateTodo";
    }

    @Override
    public StepList<UpdateTodoInput> getSteps() {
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
