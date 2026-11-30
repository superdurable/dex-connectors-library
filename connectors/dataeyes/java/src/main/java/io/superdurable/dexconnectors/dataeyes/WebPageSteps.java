// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dataeyes;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for DataEyes. */
public final class WebPageSteps {
    private WebPageSteps() {}

    /** Concrete Dex Step input for a ReadWebPage result. */
    public static final class ReadWebPageResult extends QueryResult<ReadWebPageOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ReadWebPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ReadWebPageOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ReadWebPage query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ReadWebPageInput, ReadWebPageOutput, ReadWebPageResult>
                    newReadWebPageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ReadWebPageInput, ReadWebPageOutput> operation,
                            ConnectionRef connection,
                            Function<I, ReadWebPageInput> mapInput) {
        if (!"dataeyes".equals(connection.getProvider())) {
            throw new IllegalArgumentException("DataEyes connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ReadWebPageResult::new);
    }
}
