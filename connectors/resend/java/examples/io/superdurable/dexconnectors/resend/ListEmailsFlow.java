// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List emails from Resend. */
public final class ListEmailsFlow implements Flow<ListEmailsInput> {
    private final QueryStep<ListEmailsInput, ListEmailsInput, EmailPage, ListEmailsResult> query;
    private final ReturnEmailPage complete = new ReturnEmailPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListEmailsFlow(Query<ListEmailsInput, EmailPage> operation) {
        query =
                new QueryStep<ListEmailsInput, ListEmailsInput, EmailPage, ListEmailsResult>(
                        ResendQueries.newListEmailsStep(
                                        "ListEmails",
                                        ListEmailsInput.class,
                                        new StepAnnotations(
                                                "list-emails",
                                                "Resend emails",
                                                "List emails from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnEmailPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListEmails";
    }

    @Override
    public StepList<ListEmailsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-emails group-label:"Resend emails"
    // dex:explanation text:"Return the EmailPage result."
    public static final class ReturnEmailPage implements Step<ListEmailsResult> {
        @Override
        public Class<ListEmailsResult> getInputType() {
            return ListEmailsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListEmailsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
