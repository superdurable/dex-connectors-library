// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.EventModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List events from Resend. */
public final class ListEventsFlow implements Flow<ListEventsInput> {
    private final QueryStep<ListEventsInput, ListEventsInput, EventPage, ListEventsResult> query;
    private final ReturnEventPage complete = new ReturnEventPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListEventsFlow(Query<ListEventsInput, EventPage> operation) {
        query =
                new QueryStep<ListEventsInput, ListEventsInput, EventPage, ListEventsResult>(
                        ResendQueries.newListEventsStep(
                                        "ListEvents",
                                        ListEventsInput.class,
                                        new StepAnnotations(
                                                "list-events",
                                                "Resend events",
                                                "List events from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnEventPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListEvents";
    }

    @Override
    public StepList<ListEventsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-events group-label:"Resend events"
    // dex:explanation text:"Return the EventPage result."
    public static final class ReturnEventPage implements Step<ListEventsResult> {
        @Override
        public Class<ListEventsResult> getInputType() {
            return ListEventsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListEventsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
