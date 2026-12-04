// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a page of calls from Close. */
public final class ListCallsFlow implements Flow<ListCallsFlow.ListCallsRequest> {
    /** Read a page of calls from Close. */
    public static final class ListCallsRequest {
        /** LeadID identifies the parent lead. */
        public String leadId;

        /** Skip is the zero-based offset. */
        public long skip;

        /** Limit caps calls; zero uses 100. */
        public long limit;
    }

    private final QueryStep<ListCallsRequest, ListCallsInput, CallPage, ListCallsResult> query;
    private final ReturnCallPage complete = new ReturnCallPage();

    /** Bind the Close query when the Worker registers this Flow. */
    public ListCallsFlow(Query<ListCallsInput, CallPage> operation) {
        query =
                new QueryStep<ListCallsRequest, ListCallsInput, CallPage, ListCallsResult>(
                        CloseSteps.newListCallsStep(
                                        "ListCalls",
                                        ListCallsRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read a page of calls from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input ->
                                                new ListCallsInput(
                                                        input.leadId, input.skip, input.limit))
                                .branch("listed", ReturnCallPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseListCalls";
    }

    @Override
    public StepList<ListCallsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnCallPage implements Step<ListCallsResult> {
        @Override
        public Class<ListCallsResult> getInputType() {
            return ListCallsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListCallsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
