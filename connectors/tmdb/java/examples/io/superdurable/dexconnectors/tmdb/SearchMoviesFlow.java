// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.tmdb.SearchMoviesFlow.SearchMoviesRequest;
import io.superdurable.dexconnectors.tmdb.TMDBSteps.*;

/** Search TMDB for movies. */
public final class SearchMoviesFlow implements Flow<SearchMoviesRequest> {
    /** Values entered in Dex Web when starting this Flow. */
    public static final class SearchMoviesRequest {
        /** Text to search for in TMDB. */
        public String query;

        /** One-based results page, or zero for the default. */
        public long page;
    }

    private final QueryStep<SearchMoviesRequest, SearchMoviesInput, MoviePage, SearchMoviesResult>
            query;
    private final ReturnMoviePage complete = new ReturnMoviePage();

    /** Bind the TMDB query when the Worker registers this Flow. */
    public SearchMoviesFlow(Query<SearchMoviesInput, MoviePage> operation) {
        query =
                new QueryStep<
                        SearchMoviesRequest, SearchMoviesInput, MoviePage, SearchMoviesResult>(
                        TMDBSteps.newSearchMoviesStep(
                                        "SearchMovies",
                                        SearchMoviesRequest.class,
                                        new StepAnnotations(
                                                "search-movies",
                                                "TMDB catalog",
                                                "Search TMDB for movies."),
                                        operation,
                                        new ConnectionRef("tmdb", "tmdb"),
                                        input -> new SearchMoviesInput(input.query, input.page))
                                .branch("searched", ReturnMoviePage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTMDBSearchMovies";
    }

    @Override
    public StepList<SearchMoviesRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:search-movies group-label:"TMDB catalog"
    // dex:explanation text:"Return the TMDB result."
    public static final class ReturnMoviePage implements Step<SearchMoviesResult> {
        @Override
        public Class<SearchMoviesResult> getInputType() {
            return SearchMoviesResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchMoviesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
