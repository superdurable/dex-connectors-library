// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;

/** Read one cursor page of campaigns in an ad account. */
public final class ListCampaignsFlow implements Flow<ListCampaignsFlow.Request> {
    private final Query<ListMarketingObjectsInput, MarketingObjectsPage> operation;

    /** Bind the Meta Ads Insights query when registering the Flow. */
    public ListCampaignsFlow(Query<ListMarketingObjectsInput, MarketingObjectsPage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaMetaAdsInsightsListCampaigns";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadCampaigns(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Numeric ad account ID without the act_ prefix. */
        public String accountId;

        /** Maximum objects from 1 to 500, or zero for the provider default. */
        public long limit;

        /** Previous page cursor, or blank to start on the first page. */
        public String after;
    }

    // dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
    // dex:explanation text:"Read one cursor page of campaigns in an ad account."
    public static final class ReadCampaigns implements Step<Request> {
        private final Query<ListMarketingObjectsInput, MarketingObjectsPage> operation;

        ReadCampaigns(Query<ListMarketingObjectsInput, MarketingObjectsPage> operation) {
            this.operation = operation;
        }

        @Override
        public Class<Request> getInputType() {
            return Request.class;
        }

        @Override
        public StepOptions getStepOptions() {
            return MetaAdsExampleQueries.stepOptions(operation);
        }

        @Override
        public StepDecision execute(Context context, Request input) {
            QueryResult<MarketingObjectsPage> result = MetaAdsExampleQueries.read(
                    context, operation, new ListMarketingObjectsInput(input.accountId, input.limit, input.after));
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("Meta Ads Insights listCampaigns selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
