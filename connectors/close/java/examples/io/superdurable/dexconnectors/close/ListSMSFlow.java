// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a page of sMS from Close. */
public final class ListSMSFlow implements Flow<ListSMSFlow.ListSMSRequest> {
    /** Read a page of sMS from Close. */
    public static final class ListSMSRequest {
        /** LeadID identifies the parent lead. */
        public String leadId;

        /** Skip is the zero-based offset. */
        public long skip;

        /** Limit caps messages; zero uses 100. */
        public long limit;
    }

    private final QueryStep<ListSMSRequest, ListSMSInput, SMSPage, ListSMSResult> query;
    private final ReturnSMSPage complete = new ReturnSMSPage();

    /** Bind the Close query when the Worker registers this Flow. */
    public ListSMSFlow(Query<ListSMSInput, SMSPage> operation) {
        query =
                new QueryStep<ListSMSRequest, ListSMSInput, SMSPage, ListSMSResult>(
                        CloseSteps.newListSMSStep(
                                        "ListSMS",
                                        ListSMSRequest.class,
                                        new StepAnnotations(
                                                "close", "Close", "Read a page of sMS from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input ->
                                                new ListSMSInput(
                                                        input.leadId, input.skip, input.limit))
                                .branch("listed", ReturnSMSPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseListSMS";
    }

    @Override
    public StepList<ListSMSRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnSMSPage implements Step<ListSMSResult> {
        @Override
        public Class<ListSMSResult> getInputType() {
            return ListSMSResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListSMSResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
