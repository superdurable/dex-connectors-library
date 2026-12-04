// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.BroadcastRecipientModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List broadcast recipients from Resend. */
public final class ListBroadcastRecipientsFlow implements Flow<ListBroadcastRecipientsInput> {
    private final QueryStep<
                    ListBroadcastRecipientsInput,
                    ListBroadcastRecipientsInput,
                    BroadcastRecipientPage,
                    ListBroadcastRecipientsResult>
            query;
    private final ReturnBroadcastRecipientPage complete = new ReturnBroadcastRecipientPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListBroadcastRecipientsFlow(
            Query<ListBroadcastRecipientsInput, BroadcastRecipientPage> operation) {
        query =
                new QueryStep<
                        ListBroadcastRecipientsInput,
                        ListBroadcastRecipientsInput,
                        BroadcastRecipientPage,
                        ListBroadcastRecipientsResult>(
                        ResendQueries.newListBroadcastRecipientsStep(
                                        "ListBroadcastRecipients",
                                        ListBroadcastRecipientsInput.class,
                                        new StepAnnotations(
                                                "list-broadcast-recipients",
                                                "Resend broadcast recipients",
                                                "List broadcast recipients from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnBroadcastRecipientPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListBroadcastRecipients";
    }

    @Override
    public StepList<ListBroadcastRecipientsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-broadcast-recipients group-label:"Resend broadcast recipients"
    // dex:explanation text:"Return the BroadcastRecipientPage result."
    public static final class ReturnBroadcastRecipientPage
            implements Step<ListBroadcastRecipientsResult> {
        @Override
        public Class<ListBroadcastRecipientsResult> getInputType() {
            return ListBroadcastRecipientsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListBroadcastRecipientsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
