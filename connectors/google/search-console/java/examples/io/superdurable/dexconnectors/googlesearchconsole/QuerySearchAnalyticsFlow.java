// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlesearchconsole;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleModels.*;
import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Run the Search Console querySearchAnalytics query. */
public final class QuerySearchAnalyticsFlow implements Flow<QuerySearchAnalyticsInput> {
    private final QueryStep<
                    QuerySearchAnalyticsInput,
                    QuerySearchAnalyticsInput,
                    SearchAnalyticsResult,
                    SearchAnalyticsResultResult>
            query;
    private final ReturnSearchAnalyticsResult complete = new ReturnSearchAnalyticsResult();

    /** Bind the GoogleSearchConsole query when the Worker registers this Flow. */
    public QuerySearchAnalyticsFlow(
            Query<QuerySearchAnalyticsInput, SearchAnalyticsResult> operation) {
        query =
                new QueryStep<
                        QuerySearchAnalyticsInput,
                        QuerySearchAnalyticsInput,
                        SearchAnalyticsResult,
                        SearchAnalyticsResultResult>(
                        SearchConsoleSteps.newQuerySearchAnalyticsStep(
                                        "QuerySearchAnalytics",
                                        QuerySearchAnalyticsInput.class,
                                        new StepAnnotations(
                                                "google-search-console",
                                                "Google Search Console resources",
                                                "Run the Search Console querySearchAnalytics"
                                                        + " query."),
                                        operation,
                                        new ConnectionRef(
                                                "google-search-console", "google-search-console"),
                                        input -> input)
                                .branch("queried", ReturnSearchAnalyticsResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleSearchConsoleQuerySearchAnalytics";
    }

    @Override
    public StepList<QuerySearchAnalyticsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:google-search-console group-label:"Google Search Console resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnSearchAnalyticsResult
            implements Step<SearchAnalyticsResultResult> {
        @Override
        public Class<SearchAnalyticsResultResult> getInputType() {
            return SearchAnalyticsResultResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchAnalyticsResultResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
