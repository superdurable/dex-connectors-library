// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Mark a to-do complete. */
public final class CompleteTodoFlow implements Flow<GetTodoInput> {
    private final MutationStep<GetTodoInput, GetTodoInput, TodoActionResult, TodoActionResultBranch>
            action;
    private final ReturnTodoActionResult complete = new ReturnTodoActionResult();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public CompleteTodoFlow(Mutation<GetTodoInput, TodoActionResult> operation) {
        action =
                new MutationStep<
                        GetTodoInput, GetTodoInput, TodoActionResult, TodoActionResultBranch>(
                        ResourceSteps.newCompleteTodoStep(
                                        "CompleteTodo",
                                        GetTodoInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Mark a to-do complete."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("completed", ReturnTodoActionResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampCompleteTodo";
    }

    @Override
    public StepList<GetTodoInput> getSteps() {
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
