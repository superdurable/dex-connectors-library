// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxesModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List inboxes from Resend. */
public final class ListInboxesFlow implements Flow<ListInboxesInput> {
    private final QueryStep<ListInboxesInput, ListInboxesInput, InboxPage, ListInboxesResult> query;
    private final ReturnInboxPage complete = new ReturnInboxPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListInboxesFlow(Query<ListInboxesInput, InboxPage> operation) {
        query =
                new QueryStep<ListInboxesInput, ListInboxesInput, InboxPage, ListInboxesResult>(
                        ResendQueries.newListInboxesStep(
                                        "ListInboxes",
                                        ListInboxesInput.class,
                                        new StepAnnotations(
                                                "list-inboxes",
                                                "Resend inboxes",
                                                "List inboxes from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnInboxPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListInboxes";
    }

    @Override
    public StepList<ListInboxesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-inboxes group-label:"Resend inboxes"
    // dex:explanation text:"Return the InboxPage result."
    public static final class ReturnInboxPage implements Step<ListInboxesResult> {
        @Override
        public Class<ListInboxesResult> getInputType() {
            return ListInboxesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListInboxesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
