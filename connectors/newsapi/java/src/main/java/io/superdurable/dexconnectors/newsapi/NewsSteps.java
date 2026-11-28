// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for NewsAPI. */
public final class NewsSteps {
    private NewsSteps() {}

    /** Concrete Dex Step input for a SearchArticles result. */
    public static final class SearchArticlesResult extends QueryResult<ArticlePage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SearchArticlesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ArticlePage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the SearchArticles query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, SearchArticlesInput, ArticlePage, SearchArticlesResult>
                    newSearchArticlesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchArticlesInput, ArticlePage> operation,
                            ConnectionRef connection,
                            Function<I, SearchArticlesInput> mapInput) {
        if (!"newsapi".equals(connection.getProvider())) {
            throw new IllegalArgumentException("NewsAPI connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SearchArticlesResult::new);
    }

    /** Concrete Dex Step input for a GetTopHeadlines result. */
    public static final class GetTopHeadlinesResult extends QueryResult<ArticlePage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetTopHeadlinesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ArticlePage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetTopHeadlines query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetTopHeadlinesInput, ArticlePage, GetTopHeadlinesResult>
                    newGetTopHeadlinesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetTopHeadlinesInput, ArticlePage> operation,
                            ConnectionRef connection,
                            Function<I, GetTopHeadlinesInput> mapInput) {
        if (!"newsapi".equals(connection.getProvider())) {
            throw new IllegalArgumentException("NewsAPI connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTopHeadlinesResult::new);
    }

    /** Concrete Dex Step input for a ListSources result. */
    public static final class ListSourcesResult extends QueryResult<SourcesPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListSourcesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SourcesPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListSources query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListSourcesInput, SourcesPage, ListSourcesResult>
                    newListSourcesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListSourcesInput, SourcesPage> operation,
                            ConnectionRef connection,
                            Function<I, ListSourcesInput> mapInput) {
        if (!"newsapi".equals(connection.getProvider())) {
            throw new IllegalArgumentException("NewsAPI connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListSourcesResult::new);
    }
}
