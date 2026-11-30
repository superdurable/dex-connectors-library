// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace the selected Close note fields. */
public final class UpdateNoteFlow implements Flow<UpdateNoteInput> {
    private final MutationStep<UpdateNoteInput, UpdateNoteInput, Note, UpdateNoteResult>
            replacement;
    private final ReturnNote complete = new ReturnNote();

    /** Bind the Close replacement when the Worker registers this Flow. */
    public UpdateNoteFlow(Mutation<UpdateNoteInput, Note> operation) {
        replacement =
                new MutationStep<UpdateNoteInput, UpdateNoteInput, Note, UpdateNoteResult>(
                        CloseSteps.newUpdateNoteStep(
                                        "UpdateNote",
                                        UpdateNoteInput.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Replace the selected Close note fields."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("updated", ReturnNote.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseUpdateNote";
    }

    @Override
    public StepList<UpdateNoteInput> getSteps() {
        return StepList.startStep(replacement).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnNote implements Step<UpdateNoteResult> {
        @Override
        public Class<UpdateNoteResult> getInputType() {
            return UpdateNoteResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateNoteResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
