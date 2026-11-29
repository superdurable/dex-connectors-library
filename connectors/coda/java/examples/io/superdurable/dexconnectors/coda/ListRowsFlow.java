// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.coda.CodaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one page of table rows. */
public final class ListRowsFlow implements Flow<ListRowsInput> {
    private final QueryStep<ListRowsInput, ListRowsInput, ListRowsOutput, ListRowsResult> query;
    private final ReturnListRowsOutput complete = new ReturnListRowsOutput();

    /** Bind the Coda query when the Worker registers this Flow. */
    public ListRowsFlow(Query<ListRowsInput, ListRowsOutput> operation) {
        query =
                new QueryStep<ListRowsInput, ListRowsInput, ListRowsOutput, ListRowsResult>(
                        CodaSteps.newListRowsStep(
                                        "ListRows",
                                        ListRowsInput.class,
                                        new StepAnnotations(
                                                "coda", "Coda", "Read one page of table rows."),
                                        operation,
                                        new ConnectionRef("coda", "coda"),
                                        input -> input)
                                .branch("listed", ReturnListRowsOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCodaListRows";
    }

    @Override
    public StepList<ListRowsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:coda group-label:"Coda"
    // dex:explanation text:"Return the listRows result."
    public static final class ReturnListRowsOutput implements Step<ListRowsResult> {
        @Override
        public Class<ListRowsResult> getInputType() {
            return ListRowsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListRowsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
