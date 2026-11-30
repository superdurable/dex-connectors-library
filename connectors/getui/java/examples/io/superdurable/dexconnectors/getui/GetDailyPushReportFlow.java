// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.getui;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.getui.GetDailyPushReportFlow.ReportSelection;
import io.superdurable.dexconnectors.getui.GetuiSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the daily push report. */
public final class GetDailyPushReportFlow implements Flow<ReportSelection> {
    /** Select a historical report date for the example Worker. */
    public static final class ReportSelection {
        /** Date before today in China Standard Time, formatted YYYY-MM-DD. */
        public String date;
    }

    private final QueryStep<
                    ReportSelection,
                    GetDailyPushReportInput,
                    GetDailyPushReportOutput,
                    GetDailyPushReportResult>
            query;
    private final ReturnDailyTotals complete = new ReturnDailyTotals();

    /** Bind the Getui query when the Worker registers this Flow. */
    public GetDailyPushReportFlow(
            Query<GetDailyPushReportInput, GetDailyPushReportOutput> operation) {
        query =
                new QueryStep<
                        ReportSelection,
                        GetDailyPushReportInput,
                        GetDailyPushReportOutput,
                        GetDailyPushReportResult>(
                        GetuiSteps.newGetDailyPushReportStep(
                                        "GetDailyPushReport",
                                        ReportSelection.class,
                                        new StepAnnotations(
                                                "report", "Report", "Read the daily push report."),
                                        operation,
                                        new ConnectionRef("getui", "getui"),
                                        input -> new GetDailyPushReportInput(input.date))
                                .branch("found", ReturnDailyTotals.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGetuiGetDailyPushReport";
    }

    @Override
    public StepList<ReportSelection> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:report group-label:"Report"
    // dex:explanation text:"Return the daily push report."
    public static final class ReturnDailyTotals implements Step<GetDailyPushReportResult> {
        @Override
        public Class<GetDailyPushReportResult> getInputType() {
            return GetDailyPushReportResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetDailyPushReportResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
