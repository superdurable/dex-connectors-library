// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Klaviyo. */
public final class Profiles {
    private Profiles() {}

    /** Concrete Dex Step input for a GetProfile result. */
    public static final class GetProfileResult extends QueryResult<Profile> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetProfileResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Profile value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetProfile query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetProfileInput, Profile, GetProfileResult>
                    newGetProfileStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetProfileInput, Profile> operation,
                            ConnectionRef connection,
                            Function<I, GetProfileInput> mapInput) {
        if (!"klaviyo".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Klaviyo connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetProfileResult::new);
    }

    /** Concrete Dex Step input for a ListProfiles result. */
    public static final class ListProfilesResult extends QueryResult<ProfilesPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListProfilesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ProfilesPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListProfiles query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListProfilesInput, ProfilesPage, ListProfilesResult>
                    newListProfilesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListProfilesInput, ProfilesPage> operation,
                            ConnectionRef connection,
                            Function<I, ListProfilesInput> mapInput) {
        if (!"klaviyo".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Klaviyo connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListProfilesResult::new);
    }

    /** Concrete Dex Step input for a CreateEvent result. */
    public static final class CreateEventResult extends MutationResult<EventAcceptance> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CreateEventResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EventAcceptance value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CreateEvent mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateEventInput, EventAcceptance, CreateEventResult>
                    newCreateEventStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateEventInput, EventAcceptance> operation,
                            ConnectionRef connection,
                            Function<I, CreateEventInput> mapInput) {
        if (!"klaviyo".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Klaviyo connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CreateEventResult::new);
    }
}
