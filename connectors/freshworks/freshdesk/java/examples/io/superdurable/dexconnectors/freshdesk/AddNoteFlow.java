// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.freshdesk.FreshdeskSteps.AddNoteResult;
import io.superdurable.dexconnectors.sdk.*;

/** Add a private note or public reply to a Freshdesk ticket. */
public final class AddNoteFlow implements Flow<AddNoteInput> {
    private final MutationStep<AddNoteInput, AddNoteInput, AddNoteOutput, AddNoteResult> write;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Mutation when registering the Worker. */
    public AddNoteFlow(Mutation<AddNoteInput, AddNoteOutput> operation) {
        write =
                new MutationStep<AddNoteInput, AddNoteInput, AddNoteOutput, AddNoteResult>(
                        FreshdeskSteps.newAddNoteStep(
                                        "AddNote",
                                        AddNoteInput.class,
                                        new StepAnnotations(
                                                "freshdesk",
                                                "Freshdesk",
                                                "Add a private note or public reply to a Freshdesk"
                                                        + " ticket."),
                                        operation,
                                        new ConnectionRef("freshdesk", "freshdesk"),
                                        input -> input)
                                .branch("added", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFreshdeskAddNote";
    }

    @Override
    public StepList<AddNoteInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:freshdesk group-label:"Freshdesk"
    // dex:explanation text:"Return the Freshdesk addNote result."
    public static final class ReturnResult implements Step<AddNoteResult> {
        @Override
        public Class<AddNoteResult> getInputType() {
            return AddNoteResult.class;
        }

        @Override
        public StepDecision execute(Context context, AddNoteResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
