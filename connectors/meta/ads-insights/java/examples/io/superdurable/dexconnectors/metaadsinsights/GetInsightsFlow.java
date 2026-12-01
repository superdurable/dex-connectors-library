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

/** Read one cursor page of performance metrics for an ad object. */
public final class GetInsightsFlow implements Flow<GetInsightsFlow.Request> {
    private final Query<GetInsightsInput, InsightsPage> operation;

    /** Bind the Meta Ads Insights query when registering the Flow. */
    public GetInsightsFlow(Query<GetInsightsInput, InsightsPage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaMetaAdsInsightsGetInsights";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadInsights(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Numeric object ID or an ad account ID with the act_ prefix. */
        public String objectId;

        /** Meta date preset, or blank for the provider window. */
        public String datePreset;

        /** Maximum rows from 1 to 500, or zero for the provider default. */
        public long limit;

        /** Previous page cursor, or blank to start on the first page. */
        public String after;
    }

    // dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
    // dex:explanation text:"Read one cursor page of performance metrics for an ad object."
    public static final class ReadInsights implements Step<Request> {
        private final Query<GetInsightsInput, InsightsPage> operation;

        ReadInsights(Query<GetInsightsInput, InsightsPage> operation) {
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
            QueryResult<InsightsPage> result = MetaAdsExampleQueries.read(
                    context, operation, new GetInsightsInput(input.objectId, input.datePreset, input.limit, input.after));
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("Meta Ads Insights getInsights selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
