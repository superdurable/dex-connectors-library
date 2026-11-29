// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ReportingModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get usage from Resend. */
public final class GetUsageFlow implements Flow<GetUsageInput> {
    private final QueryStep<GetUsageInput, GetUsageInput, AccountUsage, GetUsageResult> query;
    private final ReturnAccountUsage complete = new ReturnAccountUsage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetUsageFlow(Query<GetUsageInput, AccountUsage> operation) {
        query =
                new QueryStep<GetUsageInput, GetUsageInput, AccountUsage, GetUsageResult>(
                        ResendQueries.newGetUsageStep(
                                        "GetUsage",
                                        GetUsageInput.class,
                                        new StepAnnotations(
                                                "get-usage",
                                                "Resend usage and metrics",
                                                "Get usage from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnAccountUsage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetUsage";
    }

    @Override
    public StepList<GetUsageInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-usage group-label:"Resend usage and metrics"
    // dex:explanation text:"Return the AccountUsage result."
    public static final class ReturnAccountUsage implements Step<GetUsageResult> {
        @Override
        public Class<GetUsageResult> getInputType() {
            return GetUsageResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetUsageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
