// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.customerio.CustomerioSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected campaign. */
public final class GetCampaignFlow implements Flow<GetCampaignFlow.GetCampaignRequest> {
    /** Read the selected campaign. */
    public static final class GetCampaignRequest {
        /** campaignId supplied at Flow start. */
        public long campaignId;

        /** Construct a request for Dex JSON decoding. */
        public GetCampaignRequest() {}

        /** Bind the Flow start fields. */
        public GetCampaignRequest(long campaignId) {
            this.campaignId = campaignId;
        }
    }

    private final QueryStep<
                    GetCampaignRequest, GetCampaignInput, CampaignSummary, GetCampaignResult>
            query;
    private final ReturnCampaignSummary complete = new ReturnCampaignSummary();

    /** Bind the Customerio query when the Worker registers this Flow. */
    public GetCampaignFlow(Query<GetCampaignInput, CampaignSummary> operation) {
        query =
                new QueryStep<
                        GetCampaignRequest, GetCampaignInput, CampaignSummary, GetCampaignResult>(
                        CustomerioSteps.newGetCampaignStep(
                                        "GetCampaign",
                                        GetCampaignRequest.class,
                                        new StepAnnotations(
                                                "customerio",
                                                "Customerio",
                                                "Read the selected campaign."),
                                        operation,
                                        new ConnectionRef("customerio", "customerio"),
                                        input -> new GetCampaignInput(input.campaignId))
                                .branch("found", ReturnCampaignSummary.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCustomerioGetCampaign";
    }

    @Override
    public StepList<GetCampaignRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:customerio group-label:"Customerio"
    // dex:explanation text:"Return the selected Customer.io result."
    public static final class ReturnCampaignSummary implements Step<GetCampaignResult> {
        @Override
        public Class<GetCampaignResult> getInputType() {
            return GetCampaignResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetCampaignResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
