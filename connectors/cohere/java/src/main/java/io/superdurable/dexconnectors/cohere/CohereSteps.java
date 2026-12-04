// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Cohere. */
public final class CohereSteps {
    private CohereSteps() {}

    /** Concrete Dex Step input for a Chat result. */
    public static final class ChatResult extends QueryResult<ChatOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ChatResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ChatOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the Chat query to a named connection and configure its branch targets. */
    public static <I> QueryStep.ConfigBuilder<I, ChatInput, ChatOutput, ChatResult> newChatStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<ChatInput, ChatOutput> operation,
            ConnectionRef connection,
            Function<I, ChatInput> mapInput) {
        if (!"cohere".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Cohere connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType, inputType, annotations, operation, connection, mapInput, ChatResult::new);
    }

    /** Concrete Dex Step input for a Embed result. */
    public static final class EmbedResult extends QueryResult<EmbedOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public EmbedResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EmbedOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the Embed query to a named connection and configure its branch targets. */
    public static <I> QueryStep.ConfigBuilder<I, EmbedInput, EmbedOutput, EmbedResult> newEmbedStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<EmbedInput, EmbedOutput> operation,
            ConnectionRef connection,
            Function<I, EmbedInput> mapInput) {
        if (!"cohere".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Cohere connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                EmbedResult::new);
    }

    /** Concrete Dex Step input for a Rerank result. */
    public static final class RerankResult extends QueryResult<RerankOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public RerankResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") RerankOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the Rerank query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, RerankInput, RerankOutput, RerankResult> newRerankStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<RerankInput, RerankOutput> operation,
                    ConnectionRef connection,
                    Function<I, RerankInput> mapInput) {
        if (!"cohere".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Cohere connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                RerankResult::new);
    }
}
