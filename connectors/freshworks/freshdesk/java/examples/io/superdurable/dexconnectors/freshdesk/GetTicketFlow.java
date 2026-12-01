// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.freshdesk.FreshdeskSteps.GetTicketResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read a Freshdesk ticket with its requester and first conversations. */
public final class GetTicketFlow implements Flow<GetTicketInput> {
    private final QueryStep<GetTicketInput, GetTicketInput, TicketDetails, GetTicketResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public GetTicketFlow(Query<GetTicketInput, TicketDetails> operation) {
        read =
                new QueryStep<GetTicketInput, GetTicketInput, TicketDetails, GetTicketResult>(
                        FreshdeskSteps.newGetTicketStep(
                                        "GetTicket",
                                        GetTicketInput.class,
                                        new StepAnnotations(
                                                "freshdesk",
                                                "Freshdesk",
                                                "Read a Freshdesk ticket with its requester and"
                                                        + " first conversations."),
                                        operation,
                                        new ConnectionRef("freshdesk", "freshdesk"),
                                        input -> input)
                                .branch("found", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFreshdeskGetTicket";
    }

    @Override
    public StepList<GetTicketInput> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:freshdesk group-label:"Freshdesk"
    // dex:explanation text:"Return the Freshdesk getTicket result."
    public static final class ReturnResult implements Step<GetTicketResult> {
        @Override
        public Class<GetTicketResult> getInputType() {
            return GetTicketResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTicketResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
