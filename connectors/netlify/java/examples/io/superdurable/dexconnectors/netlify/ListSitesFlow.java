// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.netlify.NetlifySteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List the first page of accessible sites. */
public final class ListSitesFlow implements Flow<ListSitesFlow.ListSitesRequest> {
    /** Start a site listing with an empty input object. */
    public static final class ListSitesRequest {
        @com.fasterxml.jackson.annotation.JsonValue
        private java.util.Map<String, Object> fields() {
            return java.util.Collections.emptyMap();
        }
    }

    private final QueryStep<ListSitesRequest, ListSitesInput, SitesPage, ListSitesResult> query;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the Netlify query when the Worker registers this Flow. */
    public ListSitesFlow(Query<ListSitesInput, SitesPage> operation) {
        query =
                new QueryStep<ListSitesRequest, ListSitesInput, SitesPage, ListSitesResult>(
                        NetlifySteps.newListSitesStep(
                                        "ListSites",
                                        ListSitesRequest.class,
                                        new StepAnnotations(
                                                "netlify",
                                                "Netlify",
                                                "List the first page of accessible sites."),
                                        operation,
                                        new ConnectionRef("netlify", "netlify"),
                                        input -> new ListSitesInput())
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaNetlifyListSites";
    }

    @Override
    public StepList<ListSitesRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:netlify group-label:"Netlify"
    // dex:explanation text:"Return the selected Netlify result."
    public static final class ReturnResult implements Step<ListSitesResult> {
        @Override
        public Class<ListSitesResult> getInputType() {
            return ListSitesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListSitesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
