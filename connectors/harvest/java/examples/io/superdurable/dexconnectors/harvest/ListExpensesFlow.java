// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one page of expenses. */
public final class ListExpensesFlow implements Flow<ListExpensesInput> {
    private final QueryStep<ListExpensesInput, ListExpensesInput, ExpensePage, ListExpensesResult>
            query;
    private final ReturnExpensePage complete = new ReturnExpensePage();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public ListExpensesFlow(Query<ListExpensesInput, ExpensePage> operation) {
        query =
                new QueryStep<
                        ListExpensesInput, ListExpensesInput, ExpensePage, ListExpensesResult>(
                        HarvestSteps.newListExpensesStep(
                                        "ListExpenses",
                                        ListExpensesInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Read one page of expenses."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("listed", ReturnExpensePage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestListExpenses";
    }

    @Override
    public StepList<ListExpensesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the page of expenses."
    public static final class ReturnExpensePage implements Step<ListExpensesResult> {
        @Override
        public Class<ListExpensesResult> getInputType() {
            return ListExpensesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListExpensesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
