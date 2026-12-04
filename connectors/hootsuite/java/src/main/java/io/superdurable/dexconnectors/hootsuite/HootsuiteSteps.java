// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Typed Dex Step factories for Hootsuite operations. */
public final class HootsuiteSteps {
    private HootsuiteSteps() {}

    /** Routed Hootsuite getMessage result. */
    public static final class GetMessageResult extends QueryResult<OutboundMessage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public GetMessageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") OutboundMessage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind getMessage to the supplied Hootsuite connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetMessageInput, OutboundMessage, GetMessageResult>
                    newGetMessageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetMessageInput, OutboundMessage> query,
                            ConnectionRef connection,
                            Function<I, GetMessageInput> mapInput) {
        requireProvider(connection);
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                GetMessageResult::new);
    }

    /** Routed Hootsuite listScheduledPosts result. */
    public static final class ListScheduledPostsResult extends QueryResult<ScheduledPostsPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public ListScheduledPostsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ScheduledPostsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind listScheduledPosts to the supplied Hootsuite connection and application Step identity.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListScheduledPostsInput,
                            ScheduledPostsPage,
                            ListScheduledPostsResult>
                    newListScheduledPostsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListScheduledPostsInput, ScheduledPostsPage> query,
                            ConnectionRef connection,
                            Function<I, ListScheduledPostsInput> mapInput) {
        requireProvider(connection);
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                ListScheduledPostsResult::new);
    }

    /** Routed Hootsuite listSocialProfiles result. */
    public static final class ListSocialProfilesResult extends QueryResult<SocialProfilesPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public ListSocialProfilesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SocialProfilesPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind listSocialProfiles to the supplied Hootsuite connection and application Step identity.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListSocialProfilesInput,
                            SocialProfilesPage,
                            ListSocialProfilesResult>
                    newListSocialProfilesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListSocialProfilesInput, SocialProfilesPage> query,
                            ConnectionRef connection,
                            Function<I, ListSocialProfilesInput> mapInput) {
        requireProvider(connection);
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                ListSocialProfilesResult::new);
    }

    /** Routed Hootsuite deleteMessage result. */
    public static final class DeleteMessageResult extends MutationResult<DeletedMessage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public DeleteMessageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedMessage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind deleteMessage to the supplied Hootsuite connection and application Step identity. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteMessageInput, DeletedMessage, DeleteMessageResult>
                    newDeleteMessageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteMessageInput, DeletedMessage> mutation,
                            ConnectionRef connection,
                            Function<I, DeleteMessageInput> mapInput) {
        requireProvider(connection);
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                mutation,
                connection,
                mapInput,
                DeleteMessageResult::new);
    }

    /** Routed Hootsuite schedulePost result. */
    public static final class SchedulePostResult extends MutationResult<ScheduledPostReceipt> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public SchedulePostResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ScheduledPostReceipt value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind schedulePost to the supplied Hootsuite connection and application Step identity. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, SchedulePostInput, ScheduledPostReceipt, SchedulePostResult>
                    newSchedulePostStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SchedulePostInput, ScheduledPostReceipt> mutation,
                            ConnectionRef connection,
                            Function<I, SchedulePostInput> mapInput) {
        requireProvider(connection);
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                mutation,
                connection,
                mapInput,
                SchedulePostResult::new);
    }

    private static void requireProvider(ConnectionRef connection) {
        if (!"hootsuite".equals(connection.getProvider()))
            throw new IllegalArgumentException("Hootsuite connection provider differs");
    }
}
