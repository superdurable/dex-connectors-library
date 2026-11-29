// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.AutomationsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get automation from Resend. */
public final class GetAutomationFlow implements Flow<GetAutomationInput> {
    private final QueryStep<GetAutomationInput, GetAutomationInput, Automation, GetAutomationResult>
            query;
    private final ReturnAutomation complete = new ReturnAutomation();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetAutomationFlow(Query<GetAutomationInput, Automation> operation) {
        query =
                new QueryStep<
                        GetAutomationInput, GetAutomationInput, Automation, GetAutomationResult>(
                        ResendQueries.newGetAutomationStep(
                                        "GetAutomation",
                                        GetAutomationInput.class,
                                        new StepAnnotations(
                                                "get-automation",
                                                "Resend automations",
                                                "Get automation from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnAutomation.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetAutomation";
    }

    @Override
    public StepList<GetAutomationInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-automation group-label:"Resend automations"
    // dex:explanation text:"Return the Automation result."
    public static final class ReturnAutomation implements Step<GetAutomationResult> {
        @Override
        public Class<GetAutomationResult> getInputType() {
            return GetAutomationResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetAutomationResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
