// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.coda.CodaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one document identity. */
public final class GetDocFlow implements Flow<GetDocInput> {
    private final QueryStep<GetDocInput, GetDocInput, Doc, GetDocResult> query;
    private final ReturnDoc complete = new ReturnDoc();

    /** Bind the Coda query when the Worker registers this Flow. */
    public GetDocFlow(Query<GetDocInput, Doc> operation) {
        query =
                new QueryStep<GetDocInput, GetDocInput, Doc, GetDocResult>(
                        CodaSteps.newGetDocStep(
                                        "GetDoc",
                                        GetDocInput.class,
                                        new StepAnnotations(
                                                "coda", "Coda", "Read one document identity."),
                                        operation,
                                        new ConnectionRef("coda", "coda"),
                                        input -> input)
                                .branch("found", ReturnDoc.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCodaGetDoc";
    }

    @Override
    public StepList<GetDocInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:coda group-label:"Coda"
    // dex:explanation text:"Return the getDoc result."
    public static final class ReturnDoc implements Step<GetDocResult> {
        @Override
        public Class<GetDocResult> getInputType() {
            return GetDocResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetDocResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
