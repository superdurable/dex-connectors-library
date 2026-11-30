// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected note from Close. */
public final class GetNoteFlow implements Flow<GetNoteFlow.GetNoteRequest> {
    /** Read the selected note from Close. */
    public static final class GetNoteRequest {
        /** NoteID is the Close acti_ identifier. */
        public String noteId;
    }

    private final QueryStep<GetNoteRequest, GetNoteInput, Note, GetNoteResult> query;
    private final ReturnNote complete = new ReturnNote();

    /** Bind the Close query when the Worker registers this Flow. */
    public GetNoteFlow(Query<GetNoteInput, Note> operation) {
        query =
                new QueryStep<GetNoteRequest, GetNoteInput, Note, GetNoteResult>(
                        CloseSteps.newGetNoteStep(
                                        "GetNote",
                                        GetNoteRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Read the selected note from Close."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new GetNoteInput(input.noteId))
                                .branch("found", ReturnNote.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseGetNote";
    }

    @Override
    public StepList<GetNoteRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnNote implements Step<GetNoteResult> {
        @Override
        public Class<GetNoteResult> getInputType() {
            return GetNoteResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetNoteResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
