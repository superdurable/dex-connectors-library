// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete event from Resend. */
public final class DeleteEventFlow implements Flow<DeleteEventInput> {
    private final MutationStep<DeleteEventInput, DeleteEventInput, DeletedEvent, DeleteEventResult>
            deletion;
    private final ReturnDeletedEvent complete = new ReturnDeletedEvent();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteEventFlow(Mutation<DeleteEventInput, DeletedEvent> operation) {
        deletion =
                new MutationStep<
                        DeleteEventInput, DeleteEventInput, DeletedEvent, DeleteEventResult>(
                        ResourceDeletionSteps.newDeleteEventStep(
                                        "DeleteEvent",
                                        DeleteEventInput.class,
                                        new StepAnnotations(
                                                "delete-event",
                                                "Resend",
                                                "Delete event from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedEvent.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteEvent";
    }

    @Override
    public StepList<DeleteEventInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-event group-label:"Resend"
    // dex:explanation text:"Return the DeletedEvent result."
    public static final class ReturnDeletedEvent implements Step<DeleteEventResult> {
        @Override
        public Class<DeleteEventResult> getInputType() {
            return DeleteEventResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteEventResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
