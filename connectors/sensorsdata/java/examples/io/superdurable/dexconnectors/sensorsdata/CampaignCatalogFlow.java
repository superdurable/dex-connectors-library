// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sensorsdata;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sensorsdata.CampaignCatalog.*;

/** One provider query followed by completion with its campaign catalog. */
public final class CampaignCatalogFlow implements Flow<CampaignCatalogFlow.CampaignPageRequest> {
    /** Pagination entered when starting the Flow. */
    public static final class CampaignPageRequest {
        /** Zero-based page number. */
        public long pageNum;

        /** Size of the page, or zero for the connector default. */
        public long pageSize;

        /** Create a request for Dex Web. */
        public CampaignPageRequest() {}

        /** Select an explicit campaign page. */
        public CampaignPageRequest(long pageNum, long pageSize) {
            this.pageNum = pageNum;
            this.pageSize = pageSize;
        }
    }

    private final QueryStep<
                    CampaignPageRequest,
                    ListCampaignsInput,
                    ListCampaignsOutput,
                    ListCampaignsResult>
            query;
    private final ReturnCampaigns complete = new ReturnCampaigns();

    /** Bind the operation during Worker registration. */
    public CampaignCatalogFlow(ListCampaignsOperation operation) {
        query =
                new QueryStep<
                        CampaignPageRequest,
                        ListCampaignsInput,
                        ListCampaignsOutput,
                        ListCampaignsResult>(
                        CampaignCatalog.newListCampaignsStep(
                                        "ListCampaigns",
                                        CampaignPageRequest.class,
                                        new StepAnnotations(
                                                "campaign-catalog",
                                                "Campaign catalog",
                                                "Read the available campaign catalog."),
                                        operation,
                                        new ConnectionRef("sensorsdata", "sensorsdata"),
                                        input ->
                                                new ListCampaignsInput(
                                                        input.pageNum, input.pageSize))
                                .branch("listed", ReturnCampaigns.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSensorsDataCampaignCatalog";
    }

    @Override
    public StepList<CampaignPageRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:campaign-catalog group-label:"Campaign catalog"
    // dex:explanation text:"Complete with the provider's visible campaign catalog."
    public static final class ReturnCampaigns implements Step<ListCampaignsResult> {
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
