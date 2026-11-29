// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chinaz;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.chinaz.ChinazSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the indexed metadata for one public domain. */
public final class GetSiteTDKFlow implements Flow<GetSiteTDKInput> {
    private final QueryStep<GetSiteTDKInput, GetSiteTDKInput, SiteTDK, GetSiteTDKResult> query;
    private final ReturnSiteTDK complete = new ReturnSiteTDK();

    /** Bind the Chinaz query when the Worker registers this Flow. */
    public GetSiteTDKFlow(Query<GetSiteTDKInput, SiteTDK> operation) {
        query =
                new QueryStep<GetSiteTDKInput, GetSiteTDKInput, SiteTDK, GetSiteTDKResult>(
                        ChinazSteps.newGetSiteTDKStep(
                                        "GetSiteTDK",
                                        GetSiteTDKInput.class,
                                        new StepAnnotations(
                                                "chinaz",
                                                "Chinaz",
                                                "Read the indexed metadata for one public domain."),
                                        operation,
                                        new ConnectionRef("chinaz", "chinaz"),
                                        input -> input)
                                .branch("found", ReturnSiteTDK.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaChinazGetSiteTDK";
    }

    @Override
    public StepList<GetSiteTDKInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:chinaz group-label:"Chinaz"
    // dex:explanation text:"Return the getSiteTDK result."
    public static final class ReturnSiteTDK implements Step<GetSiteTDKResult> {
        @Override
        public Class<GetSiteTDKResult> getInputType() {
            return GetSiteTDKResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetSiteTDKResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
