// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.tmdb.SearchPeopleFlow.SearchPeopleRequest;
import io.superdurable.dexconnectors.tmdb.TMDBSteps.*;

/** Search TMDB for people. */
public final class SearchPeopleFlow implements Flow<SearchPeopleRequest> {
    /** Values entered in Dex Web when starting this Flow. */
    public static final class SearchPeopleRequest {
        /** Text to search for in TMDB. */
        public String query;

        /** One-based results page, or zero for the default. */
        public long page;
    }

    private final QueryStep<SearchPeopleRequest, SearchPeopleInput, PeoplePage, SearchPeopleResult>
            query;
    private final ReturnPeoplePage complete = new ReturnPeoplePage();

    /** Bind the TMDB query when the Worker registers this Flow. */
    public SearchPeopleFlow(Query<SearchPeopleInput, PeoplePage> operation) {
        query =
                new QueryStep<
                        SearchPeopleRequest, SearchPeopleInput, PeoplePage, SearchPeopleResult>(
                        TMDBSteps.newSearchPeopleStep(
                                        "SearchPeople",
                                        SearchPeopleRequest.class,
                                        new StepAnnotations(
                                                "search-people",
                                                "TMDB catalog",
                                                "Search TMDB for people."),
                                        operation,
                                        new ConnectionRef("tmdb", "tmdb"),
                                        input -> new SearchPeopleInput(input.query, input.page))
                                .branch("searched", ReturnPeoplePage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTMDBSearchPeople";
    }

    @Override
    public StepList<SearchPeopleRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:search-people group-label:"TMDB catalog"
    // dex:explanation text:"Return the TMDB result."
    public static final class ReturnPeoplePage implements Step<SearchPeopleResult> {
        @Override
        public Class<SearchPeopleResult> getInputType() {
            return SearchPeopleResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchPeopleResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
