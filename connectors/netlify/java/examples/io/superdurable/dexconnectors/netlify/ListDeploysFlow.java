// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.netlify.NetlifySteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List deploys belonging to a site. */
public final class ListDeploysFlow implements Flow<ListDeploysFlow.ListDeploysRequest> {
    /** List deploys belonging to a site. */
    public static final class ListDeploysRequest {
        /** Netlify siteId for this request. */
        public String siteId;
    }

    private final QueryStep<ListDeploysRequest, ListDeploysInput, DeploysPage, ListDeploysResult>
            query;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the Netlify query when the Worker registers this Flow. */
    public ListDeploysFlow(Query<ListDeploysInput, DeploysPage> operation) {
        query =
                new QueryStep<ListDeploysRequest, ListDeploysInput, DeploysPage, ListDeploysResult>(
                        NetlifySteps.newListDeploysStep(
                                        "ListDeploys",
                                        ListDeploysRequest.class,
                                        new StepAnnotations(
                                                "netlify",
                                                "Netlify",
                                                "List deploys belonging to a site."),
                                        operation,
                                        new ConnectionRef("netlify", "netlify"),
                                        input -> new ListDeploysInput(input.siteId))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaNetlifyListDeploys";
    }

    @Override
    public StepList<ListDeploysRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:netlify group-label:"Netlify"
    // dex:explanation text:"Return the selected Netlify result."
    public static final class ReturnResult implements Step<ListDeploysResult> {
        @Override
        public Class<ListDeploysResult> getInputType() {
            return ListDeploysResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListDeploysResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
