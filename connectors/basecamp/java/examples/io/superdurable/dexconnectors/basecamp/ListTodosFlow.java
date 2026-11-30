// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List pending to-dos in the selected list. */
public final class ListTodosFlow implements Flow<ListTodosInput> {
    private final QueryStep<ListTodosInput, ListTodosInput, TodosPage, TodosPageResult> query;
    private final ReturnTodosPage complete = new ReturnTodosPage();

    /** Bind the Basecamp query when the Worker registers this Flow. */
    public ListTodosFlow(Query<ListTodosInput, TodosPage> operation) {
        query =
                new QueryStep<ListTodosInput, ListTodosInput, TodosPage, TodosPageResult>(
                        ResourceSteps.newListTodosStep(
                                        "ListTodos",
                                        ListTodosInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "List pending to-dos in the selected list."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("listed", ReturnTodosPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampListTodos";
    }

    @Override
    public StepList<ListTodosInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the page of resources to the caller."
    public static final class ReturnTodosPage implements Step<TodosPageResult> {
        @Override
        public Class<TodosPageResult> getInputType() {
            return TodosPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, TodosPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
