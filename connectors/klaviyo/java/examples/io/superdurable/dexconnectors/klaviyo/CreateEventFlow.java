// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.klaviyo.CreateEventFlow.ProfileEventRequest;
import io.superdurable.dexconnectors.klaviyo.Profiles.*;
import io.superdurable.dexconnectors.sdk.*;

/** Submit a deduplicated event for the selected profile. */
public final class CreateEventFlow implements Flow<ProfileEventRequest> {
    /** Form input for this Klaviyo Flow. */
    public static final class ProfileEventRequest {
        /** Profile email. */
        public String email;

        /** Klaviyo metric name. */
        public String metricName;

        /** Optional event properties. */
        public java.util.Map<String, String> properties;

        /** Construct an empty request for Dex Web. */
        public ProfileEventRequest() {}

        /** Select the fields used by the connector Step. */
        public ProfileEventRequest(
                String email, String metricName, java.util.Map<String, String> properties) {
            this.email = email;
            this.metricName = metricName;
            this.properties = properties;
        }
    }

    private final MutationStep<
                    ProfileEventRequest, CreateEventInput, EventAcceptance, CreateEventResult>
            event;
    private final ReturnEventAcceptance complete = new ReturnEventAcceptance();

    /** Bind the Klaviyo event when the Worker registers this Flow. */
    public CreateEventFlow(Mutation<CreateEventInput, EventAcceptance> operation) {
        event =
                new MutationStep<
                        ProfileEventRequest, CreateEventInput, EventAcceptance, CreateEventResult>(
                        Profiles.newCreateEventStep(
                                        "CreateEvent",
                                        ProfileEventRequest.class,
                                        new StepAnnotations(
                                                "profiles",
                                                "Klaviyo profiles",
                                                "Submit a deduplicated event for the selected"
                                                        + " profile."),
                                        operation,
                                        new ConnectionRef("klaviyo", "klaviyo"),
                                        input ->
                                                new CreateEventInput(
                                                        input.email,
                                                        input.metricName,
                                                        input.properties))
                                .branch("accepted", ReturnEventAcceptance.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaKlaviyoCreateEvent";
    }

    @Override
    public StepList<ProfileEventRequest> getSteps() {
        return StepList.startStep(event).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:profiles group-label:"Klaviyo profiles"
    // dex:explanation text:"Return the Klaviyo result."
    public static final class ReturnEventAcceptance implements Step<CreateEventResult> {
        @Override
        public Class<CreateEventResult> getInputType() {
            return CreateEventResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateEventResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
