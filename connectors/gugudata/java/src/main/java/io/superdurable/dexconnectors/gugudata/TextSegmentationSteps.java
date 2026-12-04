// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gugudata;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for GuGuData. */
public final class TextSegmentationSteps {
    private TextSegmentationSteps() {}

    /** Concrete Dex Step input for a SegmentText result. */
    public static final class SegmentTextResult extends QueryResult<SegmentTextOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SegmentTextResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SegmentTextOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the SegmentText query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, SegmentTextInput, SegmentTextOutput, SegmentTextResult>
                    newSegmentTextStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SegmentTextInput, SegmentTextOutput> operation,
                            ConnectionRef connection,
                            Function<I, SegmentTextInput> mapInput) {
        if (!"gugudata".equals(connection.getProvider())) {
            throw new IllegalArgumentException("GuGuData connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SegmentTextResult::new);
    }
}
