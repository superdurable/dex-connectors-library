// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.mixpanel.MixpanelSteps.TrackEventResult;
import io.superdurable.dexconnectors.sdk.*;

/** Import one event with a stable deduplication key. */
public final class TrackEventFlow implements Flow<TrackEventFlow.Request> {
    /** Safe input for the TrackEvent example. */
    public static final class Request {
        /** Event name. */
        public String event;

        /** User identity. */
        public String distinctID;

        /** Event time in Unix seconds. */
        public long time;

        /** Optional non-secret event properties. */
        private java.util.Optional<java.util.Map<String, String>> properties =
                java.util.Optional.empty();

        /** Read the optional event properties supplied at Flow start. */
        public java.util.Map<String, String> getProperties() {
            return properties.orElse(null);
        }

        /** Restore the optional event properties from the Flow input. */
        public void setProperties(java.util.Map<String, String> value) {
            properties = java.util.Optional.ofNullable(value);
        }
    }

    private final MutationStep<Request, TrackEventInput, EventImportResult, TrackEventResult>
            providerStep;
    private final Complete complete = new Complete();

    /** Bind the provider operation to the static mixpanel connection. */
    public TrackEventFlow(Mutation<TrackEventInput, EventImportResult> operation) {
        providerStep =
                new MutationStep<Request, TrackEventInput, EventImportResult, TrackEventResult>(
                        MixpanelSteps.newTrackEventStep(
                                        "TrackEventInMixpanel",
                                        Request.class,
                                        new StepAnnotations(
                                                "mixpanel",
                                                "Mixpanel",
                                                "Import one event with a stable deduplication"
                                                        + " key."),
                                        operation,
                                        new ConnectionRef("mixpanel", "mixpanel"),
                                        request ->
                                                new TrackEventInput(
                                                        request.event,
                                                        request.distinctID,
                                                        request.time,
                                                        request.getProperties()))
                                .branch("imported", Complete.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaMixpanelTrackEvent";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(providerStep).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:mixpanel group-label:"Mixpanel"
    // dex:explanation text:"Complete with the Mixpanel operation result."
    public static final class Complete implements Step<TrackEventResult> {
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
