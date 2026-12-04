// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a page of contacts from Close. */
public final class ListContactsFlow implements Flow<ListContactsFlow.ListContactsRequest> {
    /** Read a page of contacts from Close. */
    public static final class ListContactsRequest {
        /** LeadID is the parent lead identifier. */
        public String leadId;

        /** Skip is the zero-based offset. */
        public long skip;

        /** Limit caps returned contacts; zero uses 100. */
        public long limit;
    }

    private final QueryStep<ListContactsRequest, ListContactsInput, ContactPage, ListContactsResult>
            query;
    private final ReturnContactPage complete = new ReturnContactPage();

    /** Bind the Close query when the Worker registers this Flow. */
    public ListContactsFlow(Query<ListContactsInput, ContactPage> operation) {
        query =
                new QueryStep<
                        ListContactsRequest, ListContactsInput, ContactPage, ListContactsResult>(
                        CloseSteps.newListContactsStep(
                                        "ListContacts",
                                        ListContactsRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read a page of contacts from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input ->
                                                new ListContactsInput(
                                                        input.leadId, input.skip, input.limit))
                                .branch("listed", ReturnContactPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseListContacts";
    }

    @Override
    public StepList<ListContactsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnContactPage implements Step<ListContactsResult> {
        @Override
        public Class<ListContactsResult> getInputType() {
            return ListContactsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListContactsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
