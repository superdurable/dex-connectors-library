// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.chargebee.ChargebeeSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one event by its Chargebee ID. */
public final class GetEventFlow implements Flow<GetEventInput> {
    private final QueryStep<GetEventInput, GetEventInput, EventSummary, GetEventResult> query;
    private final ReturnEventSummary complete = new ReturnEventSummary();

    /** Bind the Chargebee query when the Worker registers this Flow. */
    public GetEventFlow(Query<GetEventInput, EventSummary> operation) {
        query =
                new QueryStep<GetEventInput, GetEventInput, EventSummary, GetEventResult>(
                        ChargebeeSteps.newGetEventStep(
                                        "GetEvent",
                                        GetEventInput.class,
                                        new StepAnnotations(
                                                "chargebee",
                                                "Chargebee",
                                                "Read one event by its Chargebee ID."),
                                        operation,
                                        new ConnectionRef("chargebee", "chargebee"),
                                        input -> input)
                                .branch("found", ReturnEventSummary.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaChargebeeGetEvent";
    }

    @Override
    public StepList<GetEventInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:chargebee group-label:"Chargebee"
    // dex:explanation text:"Return the getEvent result."
    public static final class ReturnEventSummary implements Step<GetEventResult> {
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
