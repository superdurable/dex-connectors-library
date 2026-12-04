// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.freshdesk.FreshdeskSteps.UpdateTicketResult;
import io.superdurable.dexconnectors.sdk.*;

/** Reconcile a Freshdesk ticket with new assignments or tag changes. */
public final class UpdateTicketFlow implements Flow<UpdateTicketInput> {
    private final MutationStep<
                    UpdateTicketInput, UpdateTicketInput, UpdateTicketOutput, UpdateTicketResult>
            write;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Mutation when registering the Worker. */
    public UpdateTicketFlow(Mutation<UpdateTicketInput, UpdateTicketOutput> operation) {
        write =
                new MutationStep<
                        UpdateTicketInput,
                        UpdateTicketInput,
                        UpdateTicketOutput,
                        UpdateTicketResult>(
                        FreshdeskSteps.newUpdateTicketStep(
                                        "UpdateTicket",
                                        UpdateTicketInput.class,
                                        new StepAnnotations(
                                                "freshdesk",
                                                "Freshdesk",
                                                "Reconcile a Freshdesk ticket with new assignments"
                                                        + " or tag changes."),
                                        operation,
                                        new ConnectionRef("freshdesk", "freshdesk"),
                                        input -> input)
                                .branch("updated", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFreshdeskUpdateTicket";
    }

    @Override
    public StepList<UpdateTicketInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:freshdesk group-label:"Freshdesk"
    // dex:explanation text:"Return the Freshdesk updateTicket result."
    public static final class ReturnResult implements Step<UpdateTicketResult> {
        @Override
        public Class<UpdateTicketResult> getInputType() {
            return UpdateTicketResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateTicketResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
