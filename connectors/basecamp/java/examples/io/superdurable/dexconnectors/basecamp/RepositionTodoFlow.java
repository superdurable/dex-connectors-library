// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Set a to-do's position and optional parent list. */
public final class RepositionTodoFlow implements Flow<RepositionTodoInput> {
    private final MutationStep<
                    RepositionTodoInput,
                    RepositionTodoInput,
                    TodoActionResult,
                    TodoActionResultBranch>
            action;
    private final ReturnTodoActionResult complete = new ReturnTodoActionResult();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public RepositionTodoFlow(Mutation<RepositionTodoInput, TodoActionResult> operation) {
        action =
                new MutationStep<
                        RepositionTodoInput,
                        RepositionTodoInput,
                        TodoActionResult,
                        TodoActionResultBranch>(
                        ResourceSteps.newRepositionTodoStep(
                                        "RepositionTodo",
                                        RepositionTodoInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Set a to-do's position and optional parent list."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("repositioned", ReturnTodoActionResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampRepositionTodo";
    }

    @Override
    public StepList<RepositionTodoInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the acknowledged change to the caller."
    public static final class ReturnTodoActionResult implements Step<TodoActionResultBranch> {
        @Override
        public Class<TodoActionResultBranch> getInputType() {
            return TodoActionResultBranch.class;
        }

        @Override
        public StepDecision execute(Context context, TodoActionResultBranch result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
