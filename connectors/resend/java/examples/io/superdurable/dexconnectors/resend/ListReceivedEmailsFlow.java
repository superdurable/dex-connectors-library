// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.EmailReadsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List received emails from Resend. */
public final class ListReceivedEmailsFlow implements Flow<ListReceivedEmailsInput> {
    private final QueryStep<
                    ListReceivedEmailsInput,
                    ListReceivedEmailsInput,
                    ReceivedEmailPage,
                    ListReceivedEmailsResult>
            query;
    private final ReturnReceivedEmailPage complete = new ReturnReceivedEmailPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListReceivedEmailsFlow(Query<ListReceivedEmailsInput, ReceivedEmailPage> operation) {
        query =
                new QueryStep<
                        ListReceivedEmailsInput,
                        ListReceivedEmailsInput,
                        ReceivedEmailPage,
                        ListReceivedEmailsResult>(
                        ResendQueries.newListReceivedEmailsStep(
                                        "ListReceivedEmails",
                                        ListReceivedEmailsInput.class,
                                        new StepAnnotations(
                                                "list-received-emails",
                                                "Resend email",
                                                "List received emails from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnReceivedEmailPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListReceivedEmails";
    }

    @Override
    public StepList<ListReceivedEmailsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-received-emails group-label:"Resend email"
    // dex:explanation text:"Return the ReceivedEmailPage result."
    public static final class ReturnReceivedEmailPage implements Step<ListReceivedEmailsResult> {
        @Override
        public Class<ListReceivedEmailsResult> getInputType() {
            return ListReceivedEmailsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListReceivedEmailsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
