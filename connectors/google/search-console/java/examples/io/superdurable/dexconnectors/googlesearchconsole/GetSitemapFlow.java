// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlesearchconsole;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleModels.*;
import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Run the Search Console getSitemap query. */
public final class GetSitemapFlow implements Flow<GetSitemapInput> {
    private final QueryStep<GetSitemapInput, GetSitemapInput, Sitemap, SitemapResult> query;
    private final ReturnSitemap complete = new ReturnSitemap();

    /** Bind the GoogleSearchConsole query when the Worker registers this Flow. */
    public GetSitemapFlow(Query<GetSitemapInput, Sitemap> operation) {
        query =
                new QueryStep<GetSitemapInput, GetSitemapInput, Sitemap, SitemapResult>(
                        SearchConsoleSteps.newGetSitemapStep(
                                        "GetSitemap",
                                        GetSitemapInput.class,
                                        new StepAnnotations(
                                                "google-search-console",
                                                "Google Search Console resources",
                                                "Run the Search Console getSitemap query."),
                                        operation,
                                        new ConnectionRef(
                                                "google-search-console", "google-search-console"),
                                        input -> input)
                                .branch("found", ReturnSitemap.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleSearchConsoleGetSitemap";
    }

    @Override
    public StepList<GetSitemapInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:google-search-console group-label:"Google Search Console resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnSitemap implements Step<SitemapResult> {
        @Override
        public Class<SitemapResult> getInputType() {
            return SitemapResult.class;
        }

        @Override
        public StepDecision execute(Context context, SitemapResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
