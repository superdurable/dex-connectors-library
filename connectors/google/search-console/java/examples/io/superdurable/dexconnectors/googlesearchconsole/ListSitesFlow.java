// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlesearchconsole;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleModels.*;
import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Run the Search Console listSites query. */
public final class ListSitesFlow implements Flow<ListSitesInput> {
    private final QueryStep<ListSitesInput, ListSitesInput, SitesPage, SitesPageResult> query;
    private final ReturnSitesPage complete = new ReturnSitesPage();

    /** Bind the GoogleSearchConsole query when the Worker registers this Flow. */
    public ListSitesFlow(Query<ListSitesInput, SitesPage> operation) {
        query =
                new QueryStep<ListSitesInput, ListSitesInput, SitesPage, SitesPageResult>(
                        SearchConsoleSteps.newListSitesStep(
                                        "ListSites",
                                        ListSitesInput.class,
                                        new StepAnnotations(
                                                "google-search-console",
                                                "Google Search Console resources",
                                                "Run the Search Console listSites query."),
                                        operation,
                                        new ConnectionRef(
                                                "google-search-console", "google-search-console"),
                                        input -> input)
                                .branch("listed", ReturnSitesPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleSearchConsoleListSites";
    }

    @Override
    public StepList<ListSitesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:google-search-console group-label:"Google Search Console resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnSitesPage implements Step<SitesPageResult> {
        @Override
        public Class<SitesPageResult> getInputType() {
            return SitesPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, SitesPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
