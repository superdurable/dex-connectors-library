// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.newsapi.GetTopHeadlinesFlow.HeadlineSelectionRequest;
import io.superdurable.dexconnectors.newsapi.NewsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Fetch current headlines for a country. */
public final class GetTopHeadlinesFlow implements Flow<HeadlineSelectionRequest> {
    /** Form input for this NewsAPI Flow. */
    public static final class HeadlineSelectionRequest {
        /** Fetch current headlines for a country. */
        public String country;

        /** Construct an empty request for Dex Web. */
        public HeadlineSelectionRequest() {}

        /** Select the fields used by the connector Step. */
        public HeadlineSelectionRequest(String country) {
            this.country = country;
        }
    }

    private final QueryStep<
                    HeadlineSelectionRequest,
                    GetTopHeadlinesInput,
                    ArticlePage,
                    GetTopHeadlinesResult>
            query;
    private final ReturnArticlePage complete = new ReturnArticlePage();

    /** Bind the NewsAPI query when the Worker registers this Flow. */
    public GetTopHeadlinesFlow(Query<GetTopHeadlinesInput, ArticlePage> operation) {
        query =
                new QueryStep<
                        HeadlineSelectionRequest,
                        GetTopHeadlinesInput,
                        ArticlePage,
                        GetTopHeadlinesResult>(
                        NewsSteps.newGetTopHeadlinesStep(
                                        "GetTopHeadlines",
                                        HeadlineSelectionRequest.class,
                                        new StepAnnotations(
                                                "news",
                                                "NewsAPI news",
                                                "Fetch current headlines for a country."),
                                        operation,
                                        new ConnectionRef("newsapi", "newsapi"),
                                        input ->
                                                new GetTopHeadlinesInput(
                                                        input.country, "", null, "", 0, 0))
                                .branch("found", ReturnArticlePage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaNewsAPIGetTopHeadlines";
    }

    @Override
    public StepList<HeadlineSelectionRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:news group-label:"NewsAPI news"
    // dex:explanation text:"Return the NewsAPI result."
    public static final class ReturnArticlePage implements Step<GetTopHeadlinesResult> {
        @Override
        public Class<GetTopHeadlinesResult> getInputType() {
            return GetTopHeadlinesResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTopHeadlinesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
