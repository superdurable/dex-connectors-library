// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.tmdb.GetTVFlow.GetTVRequest;
import io.superdurable.dexconnectors.tmdb.TMDBSteps.*;

/** Read one TMDB series by ID. */
public final class GetTVFlow implements Flow<GetTVRequest> {
    /** Values entered in Dex Web when starting this Flow. */
    public static final class GetTVRequest {
        /** Positive TMDB record identifier. */
        public long id;
    }

    private final QueryStep<GetTVRequest, GetTVInput, TVSeries, GetTVResult> query;
    private final ReturnTVSeries complete = new ReturnTVSeries();

    /** Bind the TMDB query when the Worker registers this Flow. */
    public GetTVFlow(Query<GetTVInput, TVSeries> operation) {
        query =
                new QueryStep<GetTVRequest, GetTVInput, TVSeries, GetTVResult>(
                        TMDBSteps.newGetTVStep(
                                        "GetTV",
                                        GetTVRequest.class,
                                        new StepAnnotations(
                                                "get-tv",
                                                "TMDB catalog",
                                                "Read one TMDB series by ID."),
                                        operation,
                                        new ConnectionRef("tmdb", "tmdb"),
                                        input -> new GetTVInput(input.id))
                                .branch("found", ReturnTVSeries.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTMDBGetTV";
    }

    @Override
    public StepList<GetTVRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-tv group-label:"TMDB catalog"
    // dex:explanation text:"Return the TMDB result."
    public static final class ReturnTVSeries implements Step<GetTVResult> {
        @Override
        public Class<GetTVResult> getInputType() {
            return GetTVResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTVResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
