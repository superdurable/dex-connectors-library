// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.coda.CodaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one table row. */
public final class GetRowFlow implements Flow<GetRowInput> {
    private final QueryStep<GetRowInput, GetRowInput, GetRowOutput, GetRowResult> query;
    private final ReturnGetRowOutput complete = new ReturnGetRowOutput();

    /** Bind the Coda query when the Worker registers this Flow. */
    public GetRowFlow(Query<GetRowInput, GetRowOutput> operation) {
        query =
                new QueryStep<GetRowInput, GetRowInput, GetRowOutput, GetRowResult>(
                        CodaSteps.newGetRowStep(
                                        "GetRow",
                                        GetRowInput.class,
                                        new StepAnnotations("coda", "Coda", "Read one table row."),
                                        operation,
                                        new ConnectionRef("coda", "coda"),
                                        input -> input)
                                .branch("found", ReturnGetRowOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCodaGetRow";
    }

    @Override
    public StepList<GetRowInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:coda group-label:"Coda"
    // dex:explanation text:"Return the getRow result."
    public static final class ReturnGetRowOutput implements Step<GetRowResult> {
        @Override
        public Class<GetRowResult> getInputType() {
            return GetRowResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetRowResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
