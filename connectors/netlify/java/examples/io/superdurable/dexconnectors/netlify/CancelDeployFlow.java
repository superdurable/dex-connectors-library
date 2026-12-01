// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.netlify.NetlifySteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Cancel the selected Netlify deploy. */
public final class CancelDeployFlow implements Flow<CancelDeployFlow.CancelDeployRequest> {
    /** Cancel the selected Netlify deploy. */
    public static final class CancelDeployRequest {
        /** Netlify deployId for this request. */
        public String deployId;
    }

    private final MutationStep<CancelDeployRequest, CancelDeployInput, Deploy, CancelDeployResult>
            cancellation;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the Netlify cancellation when the Worker registers this Flow. */
    public CancelDeployFlow(Mutation<CancelDeployInput, Deploy> operation) {
        cancellation =
                new MutationStep<
                        CancelDeployRequest, CancelDeployInput, Deploy, CancelDeployResult>(
                        NetlifySteps.newCancelDeployStep(
                                        "CancelDeploy",
                                        CancelDeployRequest.class,
                                        new StepAnnotations(
                                                "netlify",
                                                "Netlify",
                                                "Cancel the selected Netlify deploy."),
                                        operation,
                                        new ConnectionRef("netlify", "netlify"),
                                        input -> new CancelDeployInput(input.deployId))
                                .branch("cancelled", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaNetlifyCancelDeploy";
    }

    @Override
    public StepList<CancelDeployRequest> getSteps() {
        return StepList.startStep(cancellation).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:netlify group-label:"Netlify"
    // dex:explanation text:"Return the selected Netlify result."
    public static final class ReturnResult implements Step<CancelDeployResult> {
        @Override
        public Class<CancelDeployResult> getInputType() {
            return CancelDeployResult.class;
        }

        @Override
        public StepDecision execute(Context context, CancelDeployResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
