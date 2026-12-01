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

/** Read one ad’s identity and delivery status. */
public final class GetAdFlow implements Flow<GetAdFlow.Request> {
    private final Query<GetAdInput, AdMetadata> operation;

    /** Bind the Meta Ads Insights query when registering the Flow. */
    public GetAdFlow(Query<GetAdInput, AdMetadata> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaMetaAdsInsightsGetAd";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadAd(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Numeric ad ID from Ads Manager. */
        public String adId;
    }

    // dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
    // dex:explanation text:"Read one ad’s identity and delivery status."
    public static final class ReadAd implements Step<Request> {
        private final Query<GetAdInput, AdMetadata> operation;

        ReadAd(Query<GetAdInput, AdMetadata> operation) {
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
            QueryResult<AdMetadata> result = MetaAdsExampleQueries.read(
                    context, operation, new GetAdInput(input.adId));
            if (!"found".equals(result.getBranch())) {
                return StepDecision.forceFail("Meta Ads Insights getAd selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
