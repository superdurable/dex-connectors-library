// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleanalytics;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googleanalytics.AnalyticsModels.*;
import io.superdurable.dexconnectors.googleanalytics.AnalyticsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Run the GA4 listProperties query. */
public final class ListPropertiesFlow implements Flow<ListPropertiesInput> {
    private final QueryStep<
                    ListPropertiesInput, ListPropertiesInput, PropertiesPage, PropertiesPageResult>
            query;
    private final ReturnPropertiesPage complete = new ReturnPropertiesPage();

    /** Bind the GoogleAnalytics query when the Worker registers this Flow. */
    public ListPropertiesFlow(Query<ListPropertiesInput, PropertiesPage> operation) {
        query =
                new QueryStep<
                        ListPropertiesInput,
                        ListPropertiesInput,
                        PropertiesPage,
                        PropertiesPageResult>(
                        AnalyticsSteps.newListPropertiesStep(
                                        "ListProperties",
                                        ListPropertiesInput.class,
                                        new StepAnnotations(
                                                "google-analytics-4",
                                                "Google Analytics resources",
                                                "Run the GA4 listProperties query."),
                                        operation,
                                        new ConnectionRef(
                                                "google-analytics-4", "google-analytics-4"),
                                        input -> input)
                                .branch("listed", ReturnPropertiesPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleAnalyticsListProperties";
    }

    @Override
    public StepList<ListPropertiesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:google-analytics-4 group-label:"Google Analytics resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnPropertiesPage implements Step<PropertiesPageResult> {
        @Override
        public Class<PropertiesPageResult> getInputType() {
            return PropertiesPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, PropertiesPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
