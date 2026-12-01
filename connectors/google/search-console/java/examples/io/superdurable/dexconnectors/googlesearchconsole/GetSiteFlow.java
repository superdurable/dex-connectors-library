// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlesearchconsole;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleModels.*;
import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Run the Search Console getSite query. */
public final class GetSiteFlow implements Flow<GetSiteInput> {
    private final QueryStep<GetSiteInput, GetSiteInput, Site, SiteResult> query;
    private final ReturnSite complete = new ReturnSite();

    /** Bind the GoogleSearchConsole query when the Worker registers this Flow. */
    public GetSiteFlow(Query<GetSiteInput, Site> operation) {
        query =
                new QueryStep<GetSiteInput, GetSiteInput, Site, SiteResult>(
                        SearchConsoleSteps.newGetSiteStep(
                                        "GetSite",
                                        GetSiteInput.class,
                                        new StepAnnotations(
                                                "google-search-console",
                                                "Google Search Console resources",
                                                "Run the Search Console getSite query."),
                                        operation,
                                        new ConnectionRef(
                                                "google-search-console", "google-search-console"),
                                        input -> input)
                                .branch("found", ReturnSite.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleSearchConsoleGetSite";
    }

    @Override
    public StepList<GetSiteInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:google-search-console group-label:"Google Search Console resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnSite implements Step<SiteResult> {
        @Override
        public Class<SiteResult> getInputType() {
            return SiteResult.class;
        }

        @Override
        public StepDecision execute(Context context, SiteResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
