// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a page of notes from Close. */
public final class ListNotesFlow implements Flow<ListNotesFlow.ListNotesRequest> {
    /** Read a page of notes from Close. */
    public static final class ListNotesRequest {
        /** LeadID identifies the parent lead. */
        public String leadId;

        /** Skip is the zero-based offset. */
        public long skip;

        /** Limit caps notes; zero uses 100. */
        public long limit;
    }

    private final QueryStep<ListNotesRequest, ListNotesInput, NotePage, ListNotesResult> query;
    private final ReturnNotePage complete = new ReturnNotePage();

    /** Bind the Close query when the Worker registers this Flow. */
    public ListNotesFlow(Query<ListNotesInput, NotePage> operation) {
        query =
                new QueryStep<ListNotesRequest, ListNotesInput, NotePage, ListNotesResult>(
                        CloseSteps.newListNotesStep(
                                        "ListNotes",
                                        ListNotesRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read a page of notes from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input ->
                                                new ListNotesInput(
                                                        input.leadId, input.skip, input.limit))
                                .branch("listed", ReturnNotePage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseListNotes";
    }

    @Override
    public StepList<ListNotesRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnNotePage implements Step<ListNotesResult> {
        @Override
        public Class<ListNotesResult> getInputType() {
            return ListNotesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListNotesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
