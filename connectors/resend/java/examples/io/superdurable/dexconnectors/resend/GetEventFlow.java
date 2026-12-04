// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.EventModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get event from Resend. */
public final class GetEventFlow implements Flow<GetEventInput> {
    private final QueryStep<GetEventInput, GetEventInput, Event, GetEventResult> query;
    private final ReturnEvent complete = new ReturnEvent();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetEventFlow(Query<GetEventInput, Event> operation) {
        query =
                new QueryStep<GetEventInput, GetEventInput, Event, GetEventResult>(
                        ResendQueries.newGetEventStep(
                                        "GetEvent",
                                        GetEventInput.class,
                                        new StepAnnotations(
                                                "get-event",
                                                "Resend events",
                                                "Get event from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnEvent.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetEvent";
    }

    @Override
    public StepList<GetEventInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-event group-label:"Resend events"
    // dex:explanation text:"Return the Event result."
    public static final class ReturnEvent implements Step<GetEventResult> {
        @Override
        public Class<GetEventResult> getInputType() {
            return GetEventResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetEventResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
