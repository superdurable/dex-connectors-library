// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.heap;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.heap.HeapSteps.*;
import io.superdurable.dexconnectors.heap.TrackEventFlow.EventSelection;
import io.superdurable.dexconnectors.sdk.*;

/** Run the trackEvent mutation on the named Heap environment. */
public final class TrackEventFlow implements Flow<EventSelection> {
    /** Form input for this Heap Flow. */
    public static final class EventSelection {
        /** Stable Heap user identity. */
        public String identity;

        /** Name of the event to record. */
        public String event;

        /** RFC3339 event time or blank for ingestion time. */
        public String timestamp;

        /** Selected non-secret string properties. */
        public java.util.Map<String, String> properties;

        /** Create an empty input for Dex Web. */
        public EventSelection() {}

        /** Select values for the Heap write. */
        public EventSelection(
                String identity,
                String event,
                String timestamp,
                java.util.Map<String, String> properties) {
            this.identity = identity;
            this.event = event;
            this.timestamp = timestamp;
            this.properties = properties;
        }
    }

    private final MutationStep<EventSelection, TrackEventInput, EventTracked, TrackEventResult>
            event;
    private final ReturnEventTracked complete = new ReturnEventTracked();

    /** Bind the Heap mutation when the Worker registers this Flow. */
    public TrackEventFlow(Mutation<TrackEventInput, EventTracked> operation) {
        event =
                new MutationStep<EventSelection, TrackEventInput, EventTracked, TrackEventResult>(
                        HeapSteps.newTrackEventStep(
                                        "TrackEvent",
                                        EventSelection.class,
                                        new StepAnnotations(
                                                "heap", "Heap", "Submit the trackEvent request."),
                                        operation,
                                        new ConnectionRef("heap", "heap"),
                                        input ->
                                                new TrackEventInput(
                                                        input.identity,
                                                        input.event,
                                                        input.timestamp,
                                                        input.properties))
                                .branch("tracked", ReturnEventTracked.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHeapTrackEvent";
    }

    @Override
    public StepList<EventSelection> getSteps() {
        return StepList.startStep(event).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:heap group-label:"Heap"
    // dex:explanation text:"Return the Heap result."
    public static final class ReturnEventTracked implements Step<TrackEventResult> {
        @Override
        public Class<TrackEventResult> getInputType() {
            return TrackEventResult.class;
        }

        @Override
        public StepDecision execute(Context context, TrackEventResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
