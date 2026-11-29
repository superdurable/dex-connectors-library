// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.chargebee.ChargebeeSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List a page of event metadata. */
public final class ListEventsFlow implements Flow<ListEventsInput> {
    private final QueryStep<ListEventsInput, ListEventsInput, EventPage, ListEventsResult> query;
    private final ReturnEventPage complete = new ReturnEventPage();

    /** Bind the Chargebee query when the Worker registers this Flow. */
    public ListEventsFlow(Query<ListEventsInput, EventPage> operation) {
        query =
                new QueryStep<ListEventsInput, ListEventsInput, EventPage, ListEventsResult>(
                        ChargebeeSteps.newListEventsStep(
                                        "ListEvents",
                                        ListEventsInput.class,
                                        new StepAnnotations(
                                                "chargebee",
                                                "Chargebee",
                                                "List a page of event metadata."),
                                        operation,
                                        new ConnectionRef("chargebee", "chargebee"),
                                        input -> input)
                                .branch("listed", ReturnEventPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaChargebeeListEvents";
    }

    @Override
    public StepList<ListEventsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:chargebee group-label:"Chargebee"
    // dex:explanation text:"Return the listEvents result."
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
