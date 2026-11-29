// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.AutomationsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get automation run from Resend. */
public final class GetAutomationRunFlow implements Flow<GetAutomationRunInput> {
    private final QueryStep<
                    GetAutomationRunInput,
                    GetAutomationRunInput,
                    AutomationRun,
                    GetAutomationRunResult>
            query;
    private final ReturnAutomationRun complete = new ReturnAutomationRun();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetAutomationRunFlow(Query<GetAutomationRunInput, AutomationRun> operation) {
        query =
                new QueryStep<
                        GetAutomationRunInput,
                        GetAutomationRunInput,
                        AutomationRun,
                        GetAutomationRunResult>(
                        ResendQueries.newGetAutomationRunStep(
                                        "GetAutomationRun",
                                        GetAutomationRunInput.class,
                                        new StepAnnotations(
                                                "get-automation-run",
                                                "Resend automations",
                                                "Get automation run from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnAutomationRun.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetAutomationRun";
    }

    @Override
    public StepList<GetAutomationRunInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-automation-run group-label:"Resend automations"
    // dex:explanation text:"Return the AutomationRun result."
    public static final class ReturnAutomationRun implements Step<GetAutomationRunResult> {
        @Override
        public Class<GetAutomationRunResult> getInputType() {
            return GetAutomationRunResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetAutomationRunResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
