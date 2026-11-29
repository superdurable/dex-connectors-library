// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxMessageModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Search inbox threads from Resend. */
public final class SearchInboxThreadsFlow implements Flow<SearchInboxThreadsInput> {
    private final QueryStep<
                    SearchInboxThreadsInput,
                    SearchInboxThreadsInput,
                    InboxThreadPage,
                    SearchInboxThreadsResult>
            query;
    private final ReturnInboxThreadPage complete = new ReturnInboxThreadPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public SearchInboxThreadsFlow(Query<SearchInboxThreadsInput, InboxThreadPage> operation) {
        query =
                new QueryStep<
                        SearchInboxThreadsInput,
                        SearchInboxThreadsInput,
                        InboxThreadPage,
                        SearchInboxThreadsResult>(
                        ResendQueries.newSearchInboxThreadsStep(
                                        "SearchInboxThreads",
                                        SearchInboxThreadsInput.class,
                                        new StepAnnotations(
                                                "search-inbox-threads",
                                                "Resend inbox messages",
                                                "Search inbox threads from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnInboxThreadPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendSearchInboxThreads";
    }

    @Override
    public StepList<SearchInboxThreadsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:search-inbox-threads group-label:"Resend inbox messages"
    // dex:explanation text:"Return the InboxThreadPage result."
    public static final class ReturnInboxThreadPage implements Step<SearchInboxThreadsResult> {
        @Override
        public Class<SearchInboxThreadsResult> getInputType() {
            return SearchInboxThreadsResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchInboxThreadsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
