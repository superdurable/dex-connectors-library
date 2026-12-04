// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.tmdb.GetMovieFlow.GetMovieRequest;
import io.superdurable.dexconnectors.tmdb.TMDBSteps.*;

/** Read one TMDB movie by ID. */
public final class GetMovieFlow implements Flow<GetMovieRequest> {
    /** Values entered in Dex Web when starting this Flow. */
    public static final class GetMovieRequest {
        /** Positive TMDB record identifier. */
        public long id;
    }

    private final QueryStep<GetMovieRequest, GetMovieInput, Movie, GetMovieResult> query;
    private final ReturnMovie complete = new ReturnMovie();

    /** Bind the TMDB query when the Worker registers this Flow. */
    public GetMovieFlow(Query<GetMovieInput, Movie> operation) {
        query =
                new QueryStep<GetMovieRequest, GetMovieInput, Movie, GetMovieResult>(
                        TMDBSteps.newGetMovieStep(
                                        "GetMovie",
                                        GetMovieRequest.class,
                                        new StepAnnotations(
                                                "get-movie",
                                                "TMDB catalog",
                                                "Read one TMDB movie by ID."),
                                        operation,
                                        new ConnectionRef("tmdb", "tmdb"),
                                        input -> new GetMovieInput(input.id))
                                .branch("found", ReturnMovie.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTMDBGetMovie";
    }

    @Override
    public StepList<GetMovieRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-movie group-label:"TMDB catalog"
    // dex:explanation text:"Return the TMDB result."
    public static final class ReturnMovie implements Step<GetMovieResult> {
        @Override
        public Class<GetMovieResult> getInputType() {
            return GetMovieResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetMovieResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
