// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a page of emails from Close. */
public final class ListEmailsFlow implements Flow<ListEmailsFlow.ListEmailsRequest> {
    /** Read a page of emails from Close. */
    public static final class ListEmailsRequest {
        /** LeadID identifies the parent lead. */
        public String leadId;

        /** Skip is the zero-based offset. */
        public long skip;

        /** Limit caps emails; zero uses 100. */
        public long limit;
    }

    private final QueryStep<ListEmailsRequest, ListEmailsInput, EmailPage, ListEmailsResult> query;
    private final ReturnEmailPage complete = new ReturnEmailPage();

    /** Bind the Close query when the Worker registers this Flow. */
    public ListEmailsFlow(Query<ListEmailsInput, EmailPage> operation) {
        query =
                new QueryStep<ListEmailsRequest, ListEmailsInput, EmailPage, ListEmailsResult>(
                        CloseSteps.newListEmailsStep(
                                        "ListEmails",
                                        ListEmailsRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read a page of emails from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input ->
                                                new ListEmailsInput(
                                                        input.leadId, input.skip, input.limit))
                                .branch("listed", ReturnEmailPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseListEmails";
    }

    @Override
    public StepList<ListEmailsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnEmailPage implements Step<ListEmailsResult> {
        @Override
        public Class<ListEmailsResult> getInputType() {
            return ListEmailsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListEmailsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
