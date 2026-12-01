// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.netlify.NetlifySteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one deploy belonging to a site. */
public final class GetDeployFlow implements Flow<GetDeployFlow.GetDeployRequest> {
    /** Read one deploy belonging to a site. */
    public static final class GetDeployRequest {
        /** Netlify siteId for this request. */
        public String siteId;

        /** Netlify deployId for this request. */
        public String deployId;
    }

    private final QueryStep<GetDeployRequest, GetDeployInput, Deploy, GetDeployResult> query;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the Netlify query when the Worker registers this Flow. */
    public GetDeployFlow(Query<GetDeployInput, Deploy> operation) {
        query =
                new QueryStep<GetDeployRequest, GetDeployInput, Deploy, GetDeployResult>(
                        NetlifySteps.newGetDeployStep(
                                        "GetDeploy",
                                        GetDeployRequest.class,
                                        new StepAnnotations(
                                                "netlify",
                                                "Netlify",
                                                "Read one deploy belonging to a site."),
                                        operation,
                                        new ConnectionRef("netlify", "netlify"),
                                        input -> new GetDeployInput(input.siteId, input.deployId))
                                .branch("found", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaNetlifyGetDeploy";
    }

    @Override
    public StepList<GetDeployRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:netlify group-label:"Netlify"
    // dex:explanation text:"Return the selected Netlify result."
    public static final class ReturnResult implements Step<GetDeployResult> {
        @Override
        public Class<GetDeployResult> getInputType() {
            return GetDeployResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetDeployResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
