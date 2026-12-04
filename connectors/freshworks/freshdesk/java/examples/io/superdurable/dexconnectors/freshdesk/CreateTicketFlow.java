// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.freshdesk.FreshdeskSteps.CreateTicketResult;
import io.superdurable.dexconnectors.sdk.*;

/** Create one Freshdesk ticket with a requester and description. */
public final class CreateTicketFlow implements Flow<CreateTicketInput> {
    private final MutationStep<
                    CreateTicketInput, CreateTicketInput, CreateTicketOutput, CreateTicketResult>
            write;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Mutation when registering the Worker. */
    public CreateTicketFlow(Mutation<CreateTicketInput, CreateTicketOutput> operation) {
        write =
                new MutationStep<
                        CreateTicketInput,
                        CreateTicketInput,
                        CreateTicketOutput,
                        CreateTicketResult>(
                        FreshdeskSteps.newCreateTicketStep(
                                        "CreateTicket",
                                        CreateTicketInput.class,
                                        new StepAnnotations(
                                                "freshdesk",
                                                "Freshdesk",
                                                "Create one Freshdesk ticket with a requester and"
                                                        + " description."),
                                        operation,
                                        new ConnectionRef("freshdesk", "freshdesk"),
                                        input -> input)
                                .branch("created", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFreshdeskCreateTicket";
    }

    @Override
    public StepList<CreateTicketInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:freshdesk group-label:"Freshdesk"
    // dex:explanation text:"Return the Freshdesk createTicket result."
    public static final class ReturnResult implements Step<CreateTicketResult> {
        @Override
        public Class<CreateTicketResult> getInputType() {
            return CreateTicketResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateTicketResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
