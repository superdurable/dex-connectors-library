// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.netlify.NetlifySteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Netlify site. */
public final class DeleteSiteFlow implements Flow<DeleteSiteFlow.DeleteSiteRequest> {
    /** Delete the selected Netlify site. */
    public static final class DeleteSiteRequest {
        /** Netlify siteId for this request. */
        public String siteId;
    }

    private final MutationStep<DeleteSiteRequest, DeleteSiteInput, DeletedSite, DeleteSiteResult>
            deletion;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the Netlify deletion when the Worker registers this Flow. */
    public DeleteSiteFlow(Mutation<DeleteSiteInput, DeletedSite> operation) {
        deletion =
                new MutationStep<DeleteSiteRequest, DeleteSiteInput, DeletedSite, DeleteSiteResult>(
                        NetlifySteps.newDeleteSiteStep(
                                        "DeleteSite",
                                        DeleteSiteRequest.class,
                                        new StepAnnotations(
                                                "netlify",
                                                "Netlify",
                                                "Delete the selected Netlify site."),
                                        operation,
                                        new ConnectionRef("netlify", "netlify"),
                                        input -> new DeleteSiteInput(input.siteId))
                                .branch("deleted", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaNetlifyDeleteSite";
    }

    @Override
    public StepList<DeleteSiteRequest> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:netlify group-label:"Netlify"
    // dex:explanation text:"Return the selected Netlify result."
    public static final class ReturnResult implements Step<DeleteSiteResult> {
        @Override
        public Class<DeleteSiteResult> getInputType() {
            return DeleteSiteResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteSiteResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
