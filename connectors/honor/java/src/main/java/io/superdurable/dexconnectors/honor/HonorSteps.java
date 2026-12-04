// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.honor;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Honor. */
public final class HonorSteps {
    private HonorSteps() {}

    /** Concrete Dex Step input for a LookupAppID result. */
    public static final class LookupAppIDResult extends QueryResult<LookupAppIDOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public LookupAppIDResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") LookupAppIDOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the LookupAppID query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, LookupAppIDInput, LookupAppIDOutput, LookupAppIDResult>
                    newLookupAppIDStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<LookupAppIDInput, LookupAppIDOutput> operation,
                            ConnectionRef connection,
                            Function<I, LookupAppIDInput> mapInput) {
        if (!"honor".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Honor connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                LookupAppIDResult::new);
    }
}
