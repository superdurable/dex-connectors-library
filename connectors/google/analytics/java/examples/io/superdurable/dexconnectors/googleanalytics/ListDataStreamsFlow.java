// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleanalytics;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googleanalytics.AnalyticsModels.*;
import io.superdurable.dexconnectors.googleanalytics.AnalyticsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Run the GA4 listDataStreams query. */
public final class ListDataStreamsFlow implements Flow<ListDataStreamsInput> {
    private final QueryStep<
                    ListDataStreamsInput,
                    ListDataStreamsInput,
                    DataStreamsPage,
                    DataStreamsPageResult>
            query;
    private final ReturnDataStreamsPage complete = new ReturnDataStreamsPage();

    /** Bind the GoogleAnalytics query when the Worker registers this Flow. */
    public ListDataStreamsFlow(Query<ListDataStreamsInput, DataStreamsPage> operation) {
        query =
                new QueryStep<
                        ListDataStreamsInput,
                        ListDataStreamsInput,
                        DataStreamsPage,
                        DataStreamsPageResult>(
                        AnalyticsSteps.newListDataStreamsStep(
                                        "ListDataStreams",
                                        ListDataStreamsInput.class,
                                        new StepAnnotations(
                                                "google-analytics-4",
                                                "Google Analytics resources",
                                                "Run the GA4 listDataStreams query."),
                                        operation,
                                        new ConnectionRef(
                                                "google-analytics-4", "google-analytics-4"),
                                        input -> input)
                                .branch("listed", ReturnDataStreamsPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleAnalyticsListDataStreams";
    }

    @Override
    public StepList<ListDataStreamsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:google-analytics-4 group-label:"Google Analytics resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnDataStreamsPage implements Step<DataStreamsPageResult> {
        @Override
        public Class<DataStreamsPageResult> getInputType() {
            return DataStreamsPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, DataStreamsPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
