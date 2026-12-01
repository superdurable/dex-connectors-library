// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlesearchconsole;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleModels.*;
import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Run the Search Console listSitemaps query. */
public final class ListSitemapsFlow implements Flow<ListSitemapsInput> {
    private final QueryStep<ListSitemapsInput, ListSitemapsInput, SitemapsPage, SitemapsPageResult>
            query;
    private final ReturnSitemapsPage complete = new ReturnSitemapsPage();

    /** Bind the GoogleSearchConsole query when the Worker registers this Flow. */
    public ListSitemapsFlow(Query<ListSitemapsInput, SitemapsPage> operation) {
        query =
                new QueryStep<
                        ListSitemapsInput, ListSitemapsInput, SitemapsPage, SitemapsPageResult>(
                        SearchConsoleSteps.newListSitemapsStep(
                                        "ListSitemaps",
                                        ListSitemapsInput.class,
                                        new StepAnnotations(
                                                "google-search-console",
                                                "Google Search Console resources",
                                                "Run the Search Console listSitemaps query."),
                                        operation,
                                        new ConnectionRef(
                                                "google-search-console", "google-search-console"),
                                        input -> input)
                                .branch("listed", ReturnSitemapsPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleSearchConsoleListSitemaps";
    }

    @Override
    public StepList<ListSitemapsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:google-search-console group-label:"Google Search Console resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnSitemapsPage implements Step<SitemapsPageResult> {
        @Override
        public Class<SitemapsPageResult> getInputType() {
            return SitemapsPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, SitemapsPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
