// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.textgen.*;

import java.util.function.Function;

/** Operation-specific LLM Query Step factories. */
public final class LlmSteps {
    private LlmSteps() {}

    /** Concrete Dex Step input for a GenerateText result. */
    public static final class GenerateTextResult extends QueryResult<TextGenerationResponse> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GenerateTextResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TextGenerationResponse value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GenerateText query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, TextGenerationRequest, TextGenerationResponse, GenerateTextResult>
                    newGenerateTextStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<TextGenerationRequest, TextGenerationResponse> operation,
                            ConnectionRef connection,
                            Function<I, TextGenerationRequest> mapInput) {
        if (!"llm".equals(connection.getProvider())) {
            throw new IllegalArgumentException("LLM connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GenerateTextResult::new);
    }
}
