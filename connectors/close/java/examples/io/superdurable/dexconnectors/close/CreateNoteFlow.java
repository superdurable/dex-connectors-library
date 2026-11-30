// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Close note. */
public final class CreateNoteFlow implements Flow<CreateNoteInput> {
    private final MutationStep<CreateNoteInput, CreateNoteInput, Note, CreateNoteResult> write;
    private final ReturnNote complete = new ReturnNote();

    /** Bind the Close write when the Worker registers this Flow. */
    public CreateNoteFlow(Mutation<CreateNoteInput, Note> operation) {
        write =
                new MutationStep<CreateNoteInput, CreateNoteInput, Note, CreateNoteResult>(
                        CloseSteps.newCreateNoteStep(
                                        "CreateNote",
                                        CreateNoteInput.class,
                                        new StepAnnotations(
                                                "close", "Close", "Create a Close note."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("created", ReturnNote.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseCreateNote";
    }

    @Override
    public StepList<CreateNoteInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnNote implements Step<CreateNoteResult> {
        @Override
        public Class<CreateNoteResult> getInputType() {
            return CreateNoteResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateNoteResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
