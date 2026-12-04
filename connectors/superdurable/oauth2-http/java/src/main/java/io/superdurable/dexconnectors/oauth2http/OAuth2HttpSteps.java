// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Typed Dex Step factories for OAuth 2.0 HTTP operations. */
public final class OAuth2HttpSteps {
    private OAuth2HttpSteps() {}

    /** Routed OAuth 2.0 HTTP sendRequest result. */
    public static final class SendRequestResult extends MutationResult<SendRequestOutput> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public SendRequestResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SendRequestOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind sendRequest to the supplied OAuth 2.0 HTTP connection and application Step identity. */
    public static <I>
            MutationStep.ConfigBuilder<I, SendRequestInput, SendRequestOutput, SendRequestResult>
                    newSendRequestStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SendRequestInput, SendRequestOutput> mutation,
                            ConnectionRef connection,
                            Function<I, SendRequestInput> mapInput) {
        requireProvider(connection);
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                mutation,
                connection,
                mapInput,
                SendRequestResult::new);
    }

    /** Routed OAuth 2.0 HTTP postNonIdempotent result. */
    public static final class PostNonIdempotentResult extends MutationResult<SendRequestOutput> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public PostNonIdempotentResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SendRequestOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind postNonIdempotent to the supplied OAuth 2.0 HTTP connection and application Step
     * identity.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, PostNonIdempotentInput, SendRequestOutput, PostNonIdempotentResult>
                    newPostNonIdempotentStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<PostNonIdempotentInput, SendRequestOutput> mutation,
                            ConnectionRef connection,
                            Function<I, PostNonIdempotentInput> mapInput) {
        requireProvider(connection);
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                mutation,
                connection,
                mapInput,
                PostNonIdempotentResult::new);
    }

    private static void requireProvider(ConnectionRef connection) {
        if (!OAuth2HttpClient.PROVIDER.equals(connection.getProvider()))
            throw new IllegalArgumentException("OAuth 2.0 HTTP connection provider differs");
    }
}
