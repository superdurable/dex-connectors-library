// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xtwitter;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for X. */
public final class XSteps {
    private XSteps() {}

    /** Concrete Dex Step input for a GetUser result. */
    public static final class GetUserResult extends QueryResult<UserMetadata> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetUserResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") UserMetadata value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetUser query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetUserInput, UserMetadata, GetUserResult> newGetUserStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetUserInput, UserMetadata> operation,
                    ConnectionRef connection,
                    Function<I, GetUserInput> mapInput) {
        if (!"x-twitter".equals(connection.getProvider())) {
            throw new IllegalArgumentException("X connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetUserResult::new);
    }

    /** Concrete Dex Step input for a GetPost result. */
    public static final class GetPostResult extends QueryResult<PostMetadata> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetPostResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PostMetadata value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetPost query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetPostInput, PostMetadata, GetPostResult> newGetPostStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetPostInput, PostMetadata> operation,
                    ConnectionRef connection,
                    Function<I, GetPostInput> mapInput) {
        if (!"x-twitter".equals(connection.getProvider())) {
            throw new IllegalArgumentException("X connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetPostResult::new);
    }

    /** Concrete Dex Step input for a SearchRecentPosts result. */
    public static final class SearchRecentPostsResult extends QueryResult<PostPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SearchRecentPostsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PostPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the SearchRecentPosts query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, SearchRecentPostsInput, PostPage, SearchRecentPostsResult>
                    newSearchRecentPostsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchRecentPostsInput, PostPage> operation,
                            ConnectionRef connection,
                            Function<I, SearchRecentPostsInput> mapInput) {
        if (!"x-twitter".equals(connection.getProvider())) {
            throw new IllegalArgumentException("X connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SearchRecentPostsResult::new);
    }
}
