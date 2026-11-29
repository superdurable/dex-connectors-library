// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.coda.CodaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one table identity. */
public final class GetTableFlow implements Flow<GetTableInput> {
    private final QueryStep<GetTableInput, GetTableInput, Table, GetTableResult> query;
    private final ReturnTable complete = new ReturnTable();

    /** Bind the Coda query when the Worker registers this Flow. */
    public GetTableFlow(Query<GetTableInput, Table> operation) {
        query =
                new QueryStep<GetTableInput, GetTableInput, Table, GetTableResult>(
                        CodaSteps.newGetTableStep(
                                        "GetTable",
                                        GetTableInput.class,
                                        new StepAnnotations(
                                                "coda", "Coda", "Read one table identity."),
                                        operation,
                                        new ConnectionRef("coda", "coda"),
                                        input -> input)
                                .branch("found", ReturnTable.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCodaGetTable";
    }

    @Override
    public StepList<GetTableInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:coda group-label:"Coda"
    // dex:explanation text:"Return the getTable result."
    public static final class ReturnTable implements Step<GetTableResult> {
        @Override
        public Class<GetTableResult> getInputType() {
            return GetTableResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTableResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
