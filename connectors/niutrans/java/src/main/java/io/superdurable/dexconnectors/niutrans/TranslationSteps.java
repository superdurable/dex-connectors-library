// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.niutrans;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for NiuTrans. */
public final class TranslationSteps {
    private TranslationSteps() {}

    /** Concrete Dex Step input for a TranslateText result. */
    public static final class TranslateTextResult extends QueryResult<TranslateTextOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public TranslateTextResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TranslateTextOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the TranslateText query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, TranslateTextInput, TranslateTextOutput, TranslateTextResult>
                    newTranslateTextStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<TranslateTextInput, TranslateTextOutput> operation,
                            ConnectionRef connection,
                            Function<I, TranslateTextInput> mapInput) {
        if (!"niutrans".equals(connection.getProvider())) {
            throw new IllegalArgumentException("NiuTrans connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                TranslateTextResult::new);
    }
}
