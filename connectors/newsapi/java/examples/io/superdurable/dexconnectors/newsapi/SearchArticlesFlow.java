// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.newsapi.NewsSteps.*;
import io.superdurable.dexconnectors.newsapi.SearchArticlesFlow.ArticleSearchRequest;
import io.superdurable.dexconnectors.sdk.*;

/** Search articles matching a keyword. */
public final class SearchArticlesFlow implements Flow<ArticleSearchRequest> {
    /** Form input for this NewsAPI Flow. */
    public static final class ArticleSearchRequest {
        /** Search articles matching a keyword. */
        public String query;

        /** Construct an empty request for Dex Web. */
        public ArticleSearchRequest() {}

        /** Select the fields used by the connector Step. */
        public ArticleSearchRequest(String query) {
            this.query = query;
        }
    }

    private final QueryStep<
                    ArticleSearchRequest, SearchArticlesInput, ArticlePage, SearchArticlesResult>
            query;
    private final ReturnArticlePage complete = new ReturnArticlePage();

    /** Bind the NewsAPI query when the Worker registers this Flow. */
    public SearchArticlesFlow(Query<SearchArticlesInput, ArticlePage> operation) {
        query =
                new QueryStep<
                        ArticleSearchRequest,
                        SearchArticlesInput,
                        ArticlePage,
                        SearchArticlesResult>(
                        NewsSteps.newSearchArticlesStep(
                                        "SearchArticles",
                                        ArticleSearchRequest.class,
                                        new StepAnnotations(
                                                "news",
                                                "NewsAPI news",
                                                "Search articles matching a keyword."),
                                        operation,
                                        new ConnectionRef("newsapi", "newsapi"),
                                        input ->
                                                new SearchArticlesInput(
                                                        input.query,
                                                        null,
                                                        null,
                                                        null,
                                                        null,
                                                        "",
                                                        "",
                                                        "",
                                                        "",
                                                        0,
                                                        0))
                                .branch("searched", ReturnArticlePage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaNewsAPISearchArticles";
    }

    @Override
    public StepList<ArticleSearchRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:news group-label:"NewsAPI news"
    // dex:explanation text:"Return the NewsAPI result."
    public static final class ReturnArticlePage implements Step<SearchArticlesResult> {
        @Override
        public Class<SearchArticlesResult> getInputType() {
            return SearchArticlesResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchArticlesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
