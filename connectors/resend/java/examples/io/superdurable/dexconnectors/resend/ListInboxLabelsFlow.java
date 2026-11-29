// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxesModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List inbox labels from Resend. */
public final class ListInboxLabelsFlow implements Flow<ListInboxLabelsInput> {
    private final QueryStep<
                    ListInboxLabelsInput,
                    ListInboxLabelsInput,
                    InboxLabelList,
                    ListInboxLabelsResult>
            query;
    private final ReturnInboxLabelList complete = new ReturnInboxLabelList();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListInboxLabelsFlow(Query<ListInboxLabelsInput, InboxLabelList> operation) {
        query =
                new QueryStep<
                        ListInboxLabelsInput,
                        ListInboxLabelsInput,
                        InboxLabelList,
                        ListInboxLabelsResult>(
                        ResendQueries.newListInboxLabelsStep(
                                        "ListInboxLabels",
                                        ListInboxLabelsInput.class,
                                        new StepAnnotations(
                                                "list-inbox-labels",
                                                "Resend inboxes",
                                                "List inbox labels from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnInboxLabelList.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListInboxLabels";
    }

    @Override
    public StepList<ListInboxLabelsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-inbox-labels group-label:"Resend inboxes"
    // dex:explanation text:"Return the InboxLabelList result."
    public static final class ReturnInboxLabelList implements Step<ListInboxLabelsResult> {
        @Override
        public Class<ListInboxLabelsResult> getInputType() {
            return ListInboxLabelsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListInboxLabelsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
