// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.tmdb.SearchTVFlow.SearchTVRequest;
import io.superdurable.dexconnectors.tmdb.TMDBSteps.*;

/** Search TMDB for TV series. */
public final class SearchTVFlow implements Flow<SearchTVRequest> {
    /** Values entered in Dex Web when starting this Flow. */
    public static final class SearchTVRequest {
        /** Text to search for in TMDB. */
        public String query;

        /** One-based results page, or zero for the default. */
        public long page;
    }

    private final QueryStep<SearchTVRequest, SearchTVInput, TVPage, SearchTVResult> query;
    private final ReturnTVPage complete = new ReturnTVPage();

    /** Bind the TMDB query when the Worker registers this Flow. */
    public SearchTVFlow(Query<SearchTVInput, TVPage> operation) {
        query =
                new QueryStep<SearchTVRequest, SearchTVInput, TVPage, SearchTVResult>(
                        TMDBSteps.newSearchTVStep(
                                        "SearchTV",
                                        SearchTVRequest.class,
                                        new StepAnnotations(
                                                "search-tv",
                                                "TMDB catalog",
                                                "Search TMDB for TV series."),
                                        operation,
                                        new ConnectionRef("tmdb", "tmdb"),
                                        input -> new SearchTVInput(input.query, input.page))
                                .branch("searched", ReturnTVPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTMDBSearchTV";
    }

    @Override
    public StepList<SearchTVRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:search-tv group-label:"TMDB catalog"
    // dex:explanation text:"Return the TMDB result."
    public static final class ReturnTVPage implements Step<SearchTVResult> {
        @Override
        public Class<SearchTVResult> getInputType() {
            return SearchTVResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchTVResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
