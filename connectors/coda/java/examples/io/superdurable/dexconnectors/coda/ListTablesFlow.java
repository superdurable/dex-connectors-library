// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.coda.CodaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of tables in a document. */
public final class ListTablesFlow implements Flow<ListTablesInput> {
    private final QueryStep<ListTablesInput, ListTablesInput, TablesPage, ListTablesResult> query;
    private final ReturnTablesPage complete = new ReturnTablesPage();

    /** Bind the Coda query when the Worker registers this Flow. */
    public ListTablesFlow(Query<ListTablesInput, TablesPage> operation) {
        query =
                new QueryStep<ListTablesInput, ListTablesInput, TablesPage, ListTablesResult>(
                        CodaSteps.newListTablesStep(
                                        "ListTables",
                                        ListTablesInput.class,
                                        new StepAnnotations(
                                                "coda",
                                                "Coda",
                                                "List one page of tables in a document."),
                                        operation,
                                        new ConnectionRef("coda", "coda"),
                                        input -> input)
                                .branch("listed", ReturnTablesPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCodaListTables";
    }

    @Override
    public StepList<ListTablesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:coda group-label:"Coda"
    // dex:explanation text:"Return the listTables result."
    public static final class ReturnTablesPage implements Step<ListTablesResult> {
        @Override
        public Class<ListTablesResult> getInputType() {
            return ListTablesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListTablesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
