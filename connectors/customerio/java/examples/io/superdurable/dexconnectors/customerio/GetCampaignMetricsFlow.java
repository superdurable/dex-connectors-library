// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.customerio.CustomerioSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read campaign metrics for a UTC window. */
public final class GetCampaignMetricsFlow
        implements Flow<GetCampaignMetricsFlow.GetCampaignMetricsRequest> {
    /** Read campaign metrics for a UTC window. */
    public static final class GetCampaignMetricsRequest {
        /** campaignId supplied at Flow start. */
        public long campaignId;

        /** startUnix supplied at Flow start. */
        public long startUnix;

        /** endUnix supplied at Flow start. */
        public long endUnix;

        /** resolution supplied at Flow start. */
        public String resolution;

        /** Construct a request for Dex JSON decoding. */
        public GetCampaignMetricsRequest() {}

        /** Bind the Flow start fields. */
        public GetCampaignMetricsRequest(
                long campaignId, long startUnix, long endUnix, String resolution) {
            this.campaignId = campaignId;
            this.startUnix = startUnix;
            this.endUnix = endUnix;
            this.resolution = resolution;
        }
    }

    private final QueryStep<
                    GetCampaignMetricsRequest,
                    GetCampaignMetricsInput,
                    CampaignMetrics,
                    GetCampaignMetricsResult>
            query;
    private final ReturnCampaignMetrics complete = new ReturnCampaignMetrics();

    /** Bind the Customerio query when the Worker registers this Flow. */
    public GetCampaignMetricsFlow(Query<GetCampaignMetricsInput, CampaignMetrics> operation) {
        query =
                new QueryStep<
                        GetCampaignMetricsRequest,
                        GetCampaignMetricsInput,
                        CampaignMetrics,
                        GetCampaignMetricsResult>(
                        CustomerioSteps.newGetCampaignMetricsStep(
                                        "GetCampaignMetrics",
                                        GetCampaignMetricsRequest.class,
                                        new StepAnnotations(
                                                "customerio",
                                                "Customerio",
                                                "Read campaign metrics for a UTC window."),
                                        operation,
                                        new ConnectionRef("customerio", "customerio"),
                                        input ->
                                                new GetCampaignMetricsInput(
                                                        input.campaignId,
                                                        input.startUnix,
                                                        input.endUnix,
                                                        input.resolution))
                                .branch("found", ReturnCampaignMetrics.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCustomerioGetCampaignMetrics";
    }

    @Override
    public StepList<GetCampaignMetricsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:customerio group-label:"Customerio"
    // dex:explanation text:"Return the selected Customer.io result."
    public static final class ReturnCampaignMetrics implements Step<GetCampaignMetricsResult> {
        @Override
        public Class<GetCampaignMetricsResult> getInputType() {
            return GetCampaignMetricsResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetCampaignMetricsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
