// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.klaviyo.GetProfileFlow.ProfileLookupRequest;
import io.superdurable.dexconnectors.klaviyo.Profiles.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the requested Klaviyo profile. */
public final class GetProfileFlow implements Flow<ProfileLookupRequest> {
    /** Form input for this Klaviyo Flow. */
    public static final class ProfileLookupRequest {
        /** Opaque Klaviyo profile ID. */
        public String id;

        /** Construct an empty request for Dex Web. */
        public ProfileLookupRequest() {}

        /** Select the fields used by the connector Step. */
        public ProfileLookupRequest(String id) {
            this.id = id;
        }
    }

    private final QueryStep<ProfileLookupRequest, GetProfileInput, Profile, GetProfileResult> query;
    private final ReturnProfile complete = new ReturnProfile();

    /** Bind the Klaviyo query when the Worker registers this Flow. */
    public GetProfileFlow(Query<GetProfileInput, Profile> operation) {
        query =
                new QueryStep<ProfileLookupRequest, GetProfileInput, Profile, GetProfileResult>(
                        Profiles.newGetProfileStep(
                                        "GetProfile",
                                        ProfileLookupRequest.class,
                                        new StepAnnotations(
                                                "profiles",
                                                "Klaviyo profiles",
                                                "Read the requested Klaviyo profile."),
                                        operation,
                                        new ConnectionRef("klaviyo", "klaviyo"),
                                        input -> new GetProfileInput(input.id))
                                .branch("found", ReturnProfile.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaKlaviyoGetProfile";
    }

    @Override
    public StepList<ProfileLookupRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:profiles group-label:"Klaviyo profiles"
    // dex:explanation text:"Return the Klaviyo result."
    public static final class ReturnProfile implements Step<GetProfileResult> {
        @Override
        public Class<GetProfileResult> getInputType() {
            return GetProfileResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetProfileResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
