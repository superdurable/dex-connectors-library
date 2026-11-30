// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Set a to-do list's absolute position. */
public final class RepositionTodoListFlow implements Flow<RepositionTodoListInput> {
    private final MutationStep<
                    RepositionTodoListInput,
                    RepositionTodoListInput,
                    TodoListActionResult,
                    TodoListActionResultBranch>
            action;
    private final ReturnTodoListActionResult complete = new ReturnTodoListActionResult();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public RepositionTodoListFlow(
            Mutation<RepositionTodoListInput, TodoListActionResult> operation) {
        action =
                new MutationStep<
                        RepositionTodoListInput,
                        RepositionTodoListInput,
                        TodoListActionResult,
                        TodoListActionResultBranch>(
                        ResourceSteps.newRepositionTodoListStep(
                                        "RepositionTodoList",
                                        RepositionTodoListInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Set a to-do list's absolute position."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("repositioned", ReturnTodoListActionResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampRepositionTodoList";
    }

    @Override
    public StepList<RepositionTodoListInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the acknowledged change to the caller."
    public static final class ReturnTodoListActionResult
            implements Step<TodoListActionResultBranch> {
        @Override
        public Class<TodoListActionResultBranch> getInputType() {
            return TodoListActionResultBranch.class;
        }

        @Override
        public StepDecision execute(Context context, TodoListActionResultBranch result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
