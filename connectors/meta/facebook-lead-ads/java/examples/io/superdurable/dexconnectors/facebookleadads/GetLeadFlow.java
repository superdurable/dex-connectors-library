// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.facebookleadads.FacebookLeadAdsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the identity of one lead without form answers. */
public final class GetLeadFlow implements Flow<GetLeadInput> {
    private final QueryStep<GetLeadInput, GetLeadInput, LeadMetadata, GetLeadResult> query;
    private final ReturnLeadMetadata complete = new ReturnLeadMetadata();

    /** Bind the FacebookLeadAds query when the Worker registers this Flow. */
    public GetLeadFlow(Query<GetLeadInput, LeadMetadata> operation) {
        query =
                new QueryStep<GetLeadInput, GetLeadInput, LeadMetadata, GetLeadResult>(
                        FacebookLeadAdsSteps.newGetLeadStep(
                                        "GetLead",
                                        GetLeadInput.class,
                                        new StepAnnotations(
                                                "facebook-lead-ads",
                                                "Facebook Lead Ads",
                                                "Read the identity of one lead without form"
                                                    + " answers."),
                                        operation,
                                        new ConnectionRef("facebook-lead-ads", "facebook-lead-ads"),
                                        input -> input)
                                .branch("found", ReturnLeadMetadata.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFacebookLeadAdsGetLead";
    }

    @Override
    public StepList<GetLeadInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:facebook-lead-ads group-label:"Facebook Lead Ads"
    // dex:explanation text:"Return the getLead result."
    public static final class ReturnLeadMetadata implements Step<GetLeadResult> {
        @Override
        public Class<GetLeadResult> getInputType() {
            return GetLeadResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetLeadResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
