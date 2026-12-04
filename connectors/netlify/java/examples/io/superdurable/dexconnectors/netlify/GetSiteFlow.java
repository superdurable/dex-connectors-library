// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.netlify.NetlifySteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected Netlify site. */
public final class GetSiteFlow implements Flow<GetSiteFlow.GetSiteRequest> {
    /** Read the selected Netlify site. */
    public static final class GetSiteRequest {
        /** Netlify siteId for this request. */
        public String siteId;
    }

    private final QueryStep<GetSiteRequest, GetSiteInput, Site, GetSiteResult> query;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the Netlify query when the Worker registers this Flow. */
    public GetSiteFlow(Query<GetSiteInput, Site> operation) {
        query =
                new QueryStep<GetSiteRequest, GetSiteInput, Site, GetSiteResult>(
                        NetlifySteps.newGetSiteStep(
                                        "GetSite",
                                        GetSiteRequest.class,
                                        new StepAnnotations(
                                                "netlify",
                                                "Netlify",
                                                "Read the selected Netlify site."),
                                        operation,
                                        new ConnectionRef("netlify", "netlify"),
                                        input -> new GetSiteInput(input.siteId))
                                .branch("found", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaNetlifyGetSite";
    }

    @Override
    public StepList<GetSiteRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:netlify group-label:"Netlify"
    // dex:explanation text:"Return the selected Netlify result."
    public static final class ReturnResult implements Step<GetSiteResult> {
        @Override
        public Class<GetSiteResult> getInputType() {
            return GetSiteResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetSiteResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
