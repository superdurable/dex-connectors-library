// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxMessageModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List inbox thread emails from Resend. */
public final class ListInboxThreadEmailsFlow implements Flow<ListInboxThreadEmailsInput> {
    private final QueryStep<
                    ListInboxThreadEmailsInput,
                    ListInboxThreadEmailsInput,
                    InboxThreadEmailPage,
                    ListInboxThreadEmailsResult>
            query;
    private final ReturnInboxThreadEmailPage complete = new ReturnInboxThreadEmailPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListInboxThreadEmailsFlow(
            Query<ListInboxThreadEmailsInput, InboxThreadEmailPage> operation) {
        query =
                new QueryStep<
                        ListInboxThreadEmailsInput,
                        ListInboxThreadEmailsInput,
                        InboxThreadEmailPage,
                        ListInboxThreadEmailsResult>(
                        ResendQueries.newListInboxThreadEmailsStep(
                                        "ListInboxThreadEmails",
                                        ListInboxThreadEmailsInput.class,
                                        new StepAnnotations(
                                                "list-inbox-thread-emails",
                                                "Resend inbox messages",
                                                "List inbox thread emails from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnInboxThreadEmailPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListInboxThreadEmails";
    }

    @Override
    public StepList<ListInboxThreadEmailsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-inbox-thread-emails group-label:"Resend inbox messages"
    // dex:explanation text:"Return the InboxThreadEmailPage result."
    public static final class ReturnInboxThreadEmailPage
            implements Step<ListInboxThreadEmailsResult> {
        @Override
        public Class<ListInboxThreadEmailsResult> getInputType() {
            return ListInboxThreadEmailsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListInboxThreadEmailsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
