// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleanalytics;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googleanalytics.AnalyticsModels.*;
import io.superdurable.dexconnectors.googleanalytics.AnalyticsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Run the GA4 runRealtimeReport query. */
public final class RunRealtimeReportFlow implements Flow<RunRealtimeReportInput> {
    private final QueryStep<
                    RunRealtimeReportInput, RunRealtimeReportInput, ReportPage, ReportPageResult>
            query;
    private final ReturnReportPage complete = new ReturnReportPage();

    /** Bind the GoogleAnalytics query when the Worker registers this Flow. */
    public RunRealtimeReportFlow(Query<RunRealtimeReportInput, ReportPage> operation) {
        query =
                new QueryStep<
                        RunRealtimeReportInput,
                        RunRealtimeReportInput,
                        ReportPage,
                        ReportPageResult>(
                        AnalyticsSteps.newRunRealtimeReportStep(
                                        "RunRealtimeReport",
                                        RunRealtimeReportInput.class,
                                        new StepAnnotations(
                                                "google-analytics-4",
                                                "Google Analytics resources",
                                                "Run the GA4 runRealtimeReport query."),
                                        operation,
                                        new ConnectionRef(
                                                "google-analytics-4", "google-analytics-4"),
                                        input -> input)
                                .branch("reported", ReturnReportPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGoogleAnalyticsRunRealtimeReport";
    }

    @Override
    public StepList<RunRealtimeReportInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:google-analytics-4 group-label:"Google Analytics resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnReportPage implements Step<ReportPageResult> {
        @Override
        public Class<ReportPageResult> getInputType() {
            return ReportPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, ReportPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
