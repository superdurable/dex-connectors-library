// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a page of meetings from Close. */
public final class ListMeetingsFlow implements Flow<ListMeetingsFlow.ListMeetingsRequest> {
    /** Read a page of meetings from Close. */
    public static final class ListMeetingsRequest {
        /** LeadID identifies the parent lead. */
        public String leadId;

        /** Skip is the zero-based offset. */
        public long skip;

        /** Limit caps meetings; zero uses 100. */
        public long limit;
    }

    private final QueryStep<ListMeetingsRequest, ListMeetingsInput, MeetingPage, ListMeetingsResult>
            query;
    private final ReturnMeetingPage complete = new ReturnMeetingPage();

    /** Bind the Close query when the Worker registers this Flow. */
    public ListMeetingsFlow(Query<ListMeetingsInput, MeetingPage> operation) {
        query =
                new QueryStep<
                        ListMeetingsRequest, ListMeetingsInput, MeetingPage, ListMeetingsResult>(
                        CloseSteps.newListMeetingsStep(
                                        "ListMeetings",
                                        ListMeetingsRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read a page of meetings from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input ->
                                                new ListMeetingsInput(
                                                        input.leadId, input.skip, input.limit))
                                .branch("listed", ReturnMeetingPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseListMeetings";
    }

    @Override
    public StepList<ListMeetingsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnMeetingPage implements Step<ListMeetingsResult> {
        @Override
        public Class<ListMeetingsResult> getInputType() {
            return ListMeetingsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListMeetingsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
