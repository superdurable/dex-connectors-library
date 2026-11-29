// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxMessageModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List inbox drafts from Resend. */
public final class ListInboxDraftsFlow implements Flow<ListInboxDraftsInput> {
    private final QueryStep<
                    ListInboxDraftsInput,
                    ListInboxDraftsInput,
                    InboxDraftPage,
                    ListInboxDraftsResult>
            query;
    private final ReturnInboxDraftPage complete = new ReturnInboxDraftPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListInboxDraftsFlow(Query<ListInboxDraftsInput, InboxDraftPage> operation) {
        query =
                new QueryStep<
                        ListInboxDraftsInput,
                        ListInboxDraftsInput,
                        InboxDraftPage,
                        ListInboxDraftsResult>(
                        ResendQueries.newListInboxDraftsStep(
                                        "ListInboxDrafts",
                                        ListInboxDraftsInput.class,
                                        new StepAnnotations(
                                                "list-inbox-drafts",
                                                "Resend inbox messages",
                                                "List inbox drafts from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnInboxDraftPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListInboxDrafts";
    }

    @Override
    public StepList<ListInboxDraftsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-inbox-drafts group-label:"Resend inbox messages"
    // dex:explanation text:"Return the InboxDraftPage result."
    public static final class ReturnInboxDraftPage implements Step<ListInboxDraftsResult> {
        @Override
        public Class<ListInboxDraftsResult> getInputType() {
            return ListInboxDraftsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListInboxDraftsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
