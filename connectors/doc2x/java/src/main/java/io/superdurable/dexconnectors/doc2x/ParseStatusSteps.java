// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.doc2x;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Doc2X. */
public final class ParseStatusSteps {
    private ParseStatusSteps() {}

    /** Concrete Dex Step input for a GetParseStatus result. */
    public static final class GetParseStatusResult extends QueryResult<GetParseStatusOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetParseStatusResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetParseStatusOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetParseStatus query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetParseStatusInput, GetParseStatusOutput, GetParseStatusResult>
                    newGetParseStatusStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetParseStatusInput, GetParseStatusOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetParseStatusInput> mapInput) {
        if (!"doc2x".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Doc2X connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetParseStatusResult::new);
    }
}
