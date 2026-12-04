// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ReportingModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get email metrics from Resend. */
public final class GetEmailMetricsFlow implements Flow<GetEmailMetricsInput> {
    private final QueryStep<
                    GetEmailMetricsInput, GetEmailMetricsInput, EmailMetrics, GetEmailMetricsResult>
            query;
    private final ReturnEmailMetrics complete = new ReturnEmailMetrics();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetEmailMetricsFlow(Query<GetEmailMetricsInput, EmailMetrics> operation) {
        query =
                new QueryStep<
                        GetEmailMetricsInput,
                        GetEmailMetricsInput,
                        EmailMetrics,
                        GetEmailMetricsResult>(
                        ResendQueries.newGetEmailMetricsStep(
                                        "GetEmailMetrics",
                                        GetEmailMetricsInput.class,
                                        new StepAnnotations(
                                                "get-email-metrics",
                                                "Resend usage and metrics",
                                                "Get email metrics from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnEmailMetrics.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetEmailMetrics";
    }

    @Override
    public StepList<GetEmailMetricsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-email-metrics group-label:"Resend usage and metrics"
    // dex:explanation text:"Return the EmailMetrics result."
    public static final class ReturnEmailMetrics implements Step<GetEmailMetricsResult> {
        @Override
        public Class<GetEmailMetricsResult> getInputType() {
            return GetEmailMetricsResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetEmailMetricsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
