// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List the to-do lists in the selected project tool. */
public final class ListTodoListsFlow implements Flow<ListTodoListsInput> {
    private final QueryStep<
                    ListTodoListsInput, ListTodoListsInput, TodoListsPage, TodoListsPageResult>
            query;
    private final ReturnTodoListsPage complete = new ReturnTodoListsPage();

    /** Bind the Basecamp query when the Worker registers this Flow. */
    public ListTodoListsFlow(Query<ListTodoListsInput, TodoListsPage> operation) {
        query =
                new QueryStep<
                        ListTodoListsInput, ListTodoListsInput, TodoListsPage, TodoListsPageResult>(
                        ResourceSteps.newListTodoListsStep(
                                        "ListTodoLists",
                                        ListTodoListsInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "List the to-do lists in the selected project"
                                                    + " tool."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("listed", ReturnTodoListsPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampListTodoLists";
    }

    @Override
    public StepList<ListTodoListsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the page of resources to the caller."
    public static final class ReturnTodoListsPage implements Step<TodoListsPageResult> {
        @Override
        public Class<TodoListsPageResult> getInputType() {
            return TodoListsPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, TodoListsPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
