// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Close note. */
public final class DeleteNoteFlow implements Flow<DeleteNoteFlow.DeleteNoteRequest> {
    /** Delete the selected Close note. */
    public static final class DeleteNoteRequest {
        /** NoteID identifies the note to remove. */
        public String noteId;
    }

    private final MutationStep<DeleteNoteRequest, DeleteNoteInput, DeletedNote, DeleteNoteResult>
            deletion;
    private final ReturnDeletedNote complete = new ReturnDeletedNote();

    /** Bind the Close deletion when the Worker registers this Flow. */
    public DeleteNoteFlow(Mutation<DeleteNoteInput, DeletedNote> operation) {
        deletion =
                new MutationStep<DeleteNoteRequest, DeleteNoteInput, DeletedNote, DeleteNoteResult>(
                        CloseSteps.newDeleteNoteStep(
                                        "DeleteNote",
                                        DeleteNoteRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Delete the selected Close note."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new DeleteNoteInput(input.noteId))
                                .branch("deleted", ReturnDeletedNote.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseDeleteNote";
    }

    @Override
    public StepList<DeleteNoteRequest> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnDeletedNote implements Step<DeleteNoteResult> {
        @Override
        public Class<DeleteNoteResult> getInputType() {
            return DeleteNoteResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteNoteResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
