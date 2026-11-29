// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List broadcasts from Resend. */
public final class ListBroadcastsFlow implements Flow<ListBroadcastsInput> {
    private final QueryStep<
                    ListBroadcastsInput, ListBroadcastsInput, BroadcastPage, ListBroadcastsResult>
            query;
    private final ReturnBroadcastPage complete = new ReturnBroadcastPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListBroadcastsFlow(Query<ListBroadcastsInput, BroadcastPage> operation) {
        query =
                new QueryStep<
                        ListBroadcastsInput,
                        ListBroadcastsInput,
                        BroadcastPage,
                        ListBroadcastsResult>(
                        ResendQueries.newListBroadcastsStep(
                                        "ListBroadcasts",
                                        ListBroadcastsInput.class,
                                        new StepAnnotations(
                                                "list-broadcasts",
                                                "Resend broadcasts",
                                                "List broadcasts from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnBroadcastPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListBroadcasts";
    }

    @Override
    public StepList<ListBroadcastsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-broadcasts group-label:"Resend broadcasts"
    // dex:explanation text:"Return the BroadcastPage result."
    public static final class ReturnBroadcastPage implements Step<ListBroadcastsResult> {
        @Override
        public Class<ListBroadcastsResult> getInputType() {
            return ListBroadcastsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListBroadcastsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
