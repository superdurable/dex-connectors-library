// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Trash a to-do list recording. */
public final class TrashTodoListFlow implements Flow<GetTodoListInput> {
    private final MutationStep<
                    GetTodoListInput,
                    GetTodoListInput,
                    TodoListActionResult,
                    TodoListActionResultBranch>
            action;
    private final ReturnTodoListActionResult complete = new ReturnTodoListActionResult();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public TrashTodoListFlow(Mutation<GetTodoListInput, TodoListActionResult> operation) {
        action =
                new MutationStep<
                        GetTodoListInput,
                        GetTodoListInput,
                        TodoListActionResult,
                        TodoListActionResultBranch>(
                        ResourceSteps.newTrashTodoListStep(
                                        "TrashTodoList",
                                        GetTodoListInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Trash a to-do list recording."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("trashed", ReturnTodoListActionResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampTrashTodoList";
    }

    @Override
    public StepList<GetTodoListInput> getSteps() {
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
