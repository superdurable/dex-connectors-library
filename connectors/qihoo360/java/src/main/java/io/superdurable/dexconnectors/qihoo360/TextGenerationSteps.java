// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qihoo360;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Qihoo360. */
public final class TextGenerationSteps {
    private TextGenerationSteps() {}

    /** Concrete Dex Step input for a GenerateText result. */
    public static final class GenerateTextResult extends QueryResult<GenerateTextOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GenerateTextResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GenerateTextOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GenerateText query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GenerateTextInput, GenerateTextOutput, GenerateTextResult>
                    newGenerateTextStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GenerateTextInput, GenerateTextOutput> operation,
                            ConnectionRef connection,
                            Function<I, GenerateTextInput> mapInput) {
        if (!"qihoo360".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Qihoo360 connection provider is invalid");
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
