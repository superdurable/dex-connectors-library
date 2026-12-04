// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kf5;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.kf5.KF5Steps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the ticket metadata. */
public final class GetTicketFlow implements Flow<GetTicketInput> {
    private final QueryStep<GetTicketInput, GetTicketInput, GetTicketOutput, GetTicketResult> query;
    private final ReturnTicket complete = new ReturnTicket();

    /** Bind the KF5 query when the Worker registers this Flow. */
    public GetTicketFlow(Query<GetTicketInput, GetTicketOutput> operation) {
        query =
                new QueryStep<GetTicketInput, GetTicketInput, GetTicketOutput, GetTicketResult>(
                        KF5Steps.newGetTicketStep(
                                        "GetTicket",
                                        GetTicketInput.class,
                                        new StepAnnotations(
                                                "tickets", "Tickets", "Read the ticket metadata."),
                                        operation,
                                        new ConnectionRef("kf5", "kf5"),
                                        input -> input)
                                .branch("found", ReturnTicket.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaKF5GetTicket";
    }

    @Override
    public StepList<GetTicketInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:tickets group-label:"Tickets"
    // dex:explanation text:"Return the ticket metadata."
    public static final class ReturnTicket implements Step<GetTicketResult> {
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
