// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleanalytics;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googleanalytics.AnalyticsModels.*;
import io.superdurable.dexconnectors.googleanalytics.AnalyticsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Run the GA4 getProperty query. */
public final class GetPropertyFlow implements Flow<GetPropertyInput> {
    private final QueryStep<GetPropertyInput, GetPropertyInput, Property, PropertyResult> query;
    private final ReturnProperty complete = new ReturnProperty();

    /** Bind the GoogleAnalytics query when the Worker registers this Flow. */
    public GetPropertyFlow(Query<GetPropertyInput, Property> operation) {
        query =
                new QueryStep<GetPropertyInput, GetPropertyInput, Property, PropertyResult>(
                        AnalyticsSteps.newGetPropertyStep(
                                        "GetProperty",
                                        GetPropertyInput.class,
                                        new StepAnnotations(
                                                "google-analytics-4",
                                                "Google Analytics resources",
                                                "Run the GA4 getProperty query."),
                                        operation,
                                        new ConnectionRef(
                                                "google-analytics-4", "google-analytics-4"),
                                        input -> input)
                                .branch("found", ReturnProperty.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleAnalyticsGetProperty";
    }

    @Override
    public StepList<GetPropertyInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:google-analytics-4 group-label:"Google Analytics resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnProperty implements Step<PropertyResult> {
        @Override
        public Class<PropertyResult> getInputType() {
            return PropertyResult.class;
        }

        @Override
        public StepDecision execute(Context context, PropertyResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
