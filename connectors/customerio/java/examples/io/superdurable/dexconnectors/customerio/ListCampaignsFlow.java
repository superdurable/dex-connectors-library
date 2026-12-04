// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.customerio.CustomerioSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List workspace campaigns. */
public final class ListCampaignsFlow implements Flow<ListCampaignsFlow.ListCampaignsRequest> {
    /** List workspace campaigns. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder
    public static final class ListCampaignsRequest {}

    private final QueryStep<
                    ListCampaignsRequest, ListCampaignsInput, CampaignsPage, ListCampaignsResult>
            query;
    private final ReturnCampaignsPage complete = new ReturnCampaignsPage();

    /** Bind the Customerio query when the Worker registers this Flow. */
    public ListCampaignsFlow(Query<ListCampaignsInput, CampaignsPage> operation) {
        query =
                new QueryStep<
                        ListCampaignsRequest,
                        ListCampaignsInput,
                        CampaignsPage,
                        ListCampaignsResult>(
                        CustomerioSteps.newListCampaignsStep(
                                        "ListCampaigns",
                                        ListCampaignsRequest.class,
                                        new StepAnnotations(
                                                "customerio",
                                                "Customerio",
                                                "List workspace campaigns."),
                                        operation,
                                        new ConnectionRef("customerio", "customerio"),
                                        input -> new ListCampaignsInput())
                                .branch("listed", ReturnCampaignsPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCustomerioListCampaigns";
    }

    @Override
    public StepList<ListCampaignsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:customerio group-label:"Customerio"
    // dex:explanation text:"Return the selected Customer.io result."
    public static final class ReturnCampaignsPage implements Step<ListCampaignsResult> {
        @Override
        public Class<ListCampaignsResult> getInputType() {
            return ListCampaignsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListCampaignsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
