// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.AutomationsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List automations from Resend. */
public final class ListAutomationsFlow implements Flow<ListAutomationsInput> {
    private final QueryStep<
                    ListAutomationsInput,
                    ListAutomationsInput,
                    AutomationPage,
                    ListAutomationsResult>
            query;
    private final ReturnAutomationPage complete = new ReturnAutomationPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListAutomationsFlow(Query<ListAutomationsInput, AutomationPage> operation) {
        query =
                new QueryStep<
                        ListAutomationsInput,
                        ListAutomationsInput,
                        AutomationPage,
                        ListAutomationsResult>(
                        ResendQueries.newListAutomationsStep(
                                        "ListAutomations",
                                        ListAutomationsInput.class,
                                        new StepAnnotations(
                                                "list-automations",
                                                "Resend automations",
                                                "List automations from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnAutomationPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListAutomations";
    }

    @Override
    public StepList<ListAutomationsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-automations group-label:"Resend automations"
    // dex:explanation text:"Return the AutomationPage result."
    public static final class ReturnAutomationPage implements Step<ListAutomationsResult> {
        @Override
        public Class<ListAutomationsResult> getInputType() {
            return ListAutomationsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListAutomationsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
