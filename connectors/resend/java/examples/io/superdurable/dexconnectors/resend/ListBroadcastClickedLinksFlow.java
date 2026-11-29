// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.AccountReadsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List broadcast clicked links from Resend. */
public final class ListBroadcastClickedLinksFlow implements Flow<ListBroadcastClickedLinksInput> {
    private final QueryStep<
                    ListBroadcastClickedLinksInput,
                    ListBroadcastClickedLinksInput,
                    BroadcastClickedLinkPage,
                    ListBroadcastClickedLinksResult>
            query;
    private final ReturnBroadcastClickedLinkPage complete = new ReturnBroadcastClickedLinkPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListBroadcastClickedLinksFlow(
            Query<ListBroadcastClickedLinksInput, BroadcastClickedLinkPage> operation) {
        query =
                new QueryStep<
                        ListBroadcastClickedLinksInput,
                        ListBroadcastClickedLinksInput,
                        BroadcastClickedLinkPage,
                        ListBroadcastClickedLinksResult>(
                        ResendQueries.newListBroadcastClickedLinksStep(
                                        "ListBroadcastClickedLinks",
                                        ListBroadcastClickedLinksInput.class,
                                        new StepAnnotations(
                                                "list-broadcast-clicked-links",
                                                "Resend domains, logs and broadcasts",
                                                "List broadcast clicked links from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnBroadcastClickedLinkPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListBroadcastClickedLinks";
    }

    @Override
    public StepList<ListBroadcastClickedLinksInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-broadcast-clicked-links group-label:"Resend domains, logs and broadcasts"
    // dex:explanation text:"Return the BroadcastClickedLinkPage result."
    public static final class ReturnBroadcastClickedLinkPage
            implements Step<ListBroadcastClickedLinksResult> {
        @Override
        public Class<ListBroadcastClickedLinksResult> getInputType() {
            return ListBroadcastClickedLinksResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListBroadcastClickedLinksResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
