// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxMessageModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List inbox threads from Resend. */
public final class ListInboxThreadsFlow implements Flow<ListInboxThreadsInput> {
    private final QueryStep<
                    ListInboxThreadsInput,
                    ListInboxThreadsInput,
                    InboxThreadPage,
                    ListInboxThreadsResult>
            query;
    private final ReturnInboxThreadPage complete = new ReturnInboxThreadPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListInboxThreadsFlow(Query<ListInboxThreadsInput, InboxThreadPage> operation) {
        query =
                new QueryStep<
                        ListInboxThreadsInput,
                        ListInboxThreadsInput,
                        InboxThreadPage,
                        ListInboxThreadsResult>(
                        ResendQueries.newListInboxThreadsStep(
                                        "ListInboxThreads",
                                        ListInboxThreadsInput.class,
                                        new StepAnnotations(
                                                "list-inbox-threads",
                                                "Resend inbox messages",
                                                "List inbox threads from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnInboxThreadPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListInboxThreads";
    }

    @Override
    public StepList<ListInboxThreadsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-inbox-threads group-label:"Resend inbox messages"
    // dex:explanation text:"Return the InboxThreadPage result."
    public static final class ReturnInboxThreadPage implements Step<ListInboxThreadsResult> {
        @Override
        public Class<ListInboxThreadsResult> getInputType() {
            return ListInboxThreadsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListInboxThreadsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
