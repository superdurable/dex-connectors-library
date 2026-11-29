// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.AutomationsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List automation runs from Resend. */
public final class ListAutomationRunsFlow implements Flow<ListAutomationRunsInput> {
    private final QueryStep<
                    ListAutomationRunsInput,
                    ListAutomationRunsInput,
                    AutomationRunPage,
                    ListAutomationRunsResult>
            query;
    private final ReturnAutomationRunPage complete = new ReturnAutomationRunPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListAutomationRunsFlow(Query<ListAutomationRunsInput, AutomationRunPage> operation) {
        query =
                new QueryStep<
                        ListAutomationRunsInput,
                        ListAutomationRunsInput,
                        AutomationRunPage,
                        ListAutomationRunsResult>(
                        ResendQueries.newListAutomationRunsStep(
                                        "ListAutomationRuns",
                                        ListAutomationRunsInput.class,
                                        new StepAnnotations(
                                                "list-automation-runs",
                                                "Resend automations",
                                                "List automation runs from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnAutomationRunPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListAutomationRuns";
    }

    @Override
    public StepList<ListAutomationRunsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-automation-runs group-label:"Resend automations"
    // dex:explanation text:"Return the AutomationRunPage result."
    public static final class ReturnAutomationRunPage implements Step<ListAutomationRunsResult> {
        @Override
        public Class<ListAutomationRunsResult> getInputType() {
            return ListAutomationRunsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListAutomationRunsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
