// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.coda.CodaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of table columns. */
public final class ListColumnsFlow implements Flow<ListColumnsInput> {
    private final QueryStep<ListColumnsInput, ListColumnsInput, ColumnsPage, ListColumnsResult>
            query;
    private final ReturnColumnsPage complete = new ReturnColumnsPage();

    /** Bind the Coda query when the Worker registers this Flow. */
    public ListColumnsFlow(Query<ListColumnsInput, ColumnsPage> operation) {
        query =
                new QueryStep<ListColumnsInput, ListColumnsInput, ColumnsPage, ListColumnsResult>(
                        CodaSteps.newListColumnsStep(
                                        "ListColumns",
                                        ListColumnsInput.class,
                                        new StepAnnotations(
                                                "coda", "Coda", "List one page of table columns."),
                                        operation,
                                        new ConnectionRef("coda", "coda"),
                                        input -> input)
                                .branch("listed", ReturnColumnsPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCodaListColumns";
    }

    @Override
    public StepList<ListColumnsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:coda group-label:"Coda"
    // dex:explanation text:"Return the listColumns result."
    public static final class ReturnColumnsPage implements Step<ListColumnsResult> {
        @Override
        public Class<ListColumnsResult> getInputType() {
            return ListColumnsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListColumnsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
