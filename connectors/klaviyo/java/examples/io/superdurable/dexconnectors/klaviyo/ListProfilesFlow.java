// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.klaviyo.ListProfilesFlow.ProfilePageRequest;
import io.superdurable.dexconnectors.klaviyo.Profiles.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one filtered directory page. */
public final class ListProfilesFlow implements Flow<ProfilePageRequest> {
    /** Form input for this Klaviyo Flow. */
    public static final class ProfilePageRequest {
        /** Maximum number of profiles to read. */
        public long pageSize;

        /** Opaque continuation cursor. */
        public String cursor;

        /** Optional exact email match. */
        public String email;

        /** Construct an empty request for Dex Web. */
        public ProfilePageRequest() {}

        /** Select the fields used by the connector Step. */
        public ProfilePageRequest(long pageSize, String cursor, String email) {
            this.pageSize = pageSize;
            this.cursor = cursor;
            this.email = email;
        }
    }

    private final QueryStep<ProfilePageRequest, ListProfilesInput, ProfilesPage, ListProfilesResult>
            query;
    private final ReturnProfilesPage complete = new ReturnProfilesPage();

    /** Bind the Klaviyo query when the Worker registers this Flow. */
    public ListProfilesFlow(Query<ListProfilesInput, ProfilesPage> operation) {
        query =
                new QueryStep<
                        ProfilePageRequest, ListProfilesInput, ProfilesPage, ListProfilesResult>(
                        Profiles.newListProfilesStep(
                                        "ListProfiles",
                                        ProfilePageRequest.class,
                                        new StepAnnotations(
                                                "profiles",
                                                "Klaviyo profiles",
                                                "Read one filtered directory page."),
                                        operation,
                                        new ConnectionRef("klaviyo", "klaviyo"),
                                        input ->
                                                new ListProfilesInput(
                                                        input.pageSize, input.cursor, input.email))
                                .branch("listed", ReturnProfilesPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaKlaviyoListProfiles";
    }

    @Override
    public StepList<ProfilePageRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:profiles group-label:"Klaviyo profiles"
    // dex:explanation text:"Return the Klaviyo result."
    public static final class ReturnProfilesPage implements Step<ListProfilesResult> {
        @Override
        public Class<ListProfilesResult> getInputType() {
            return ListProfilesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListProfilesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
