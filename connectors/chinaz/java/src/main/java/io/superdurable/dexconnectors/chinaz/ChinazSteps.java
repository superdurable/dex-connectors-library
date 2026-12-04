// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chinaz;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Chinaz. */
public final class ChinazSteps {
    private ChinazSteps() {}

    /** Concrete Dex Step input for a GetSiteTDK result. */
    public static final class GetSiteTDKResult extends QueryResult<SiteTDK> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetSiteTDKResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SiteTDK value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetSiteTDK query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetSiteTDKInput, SiteTDK, GetSiteTDKResult>
                    newGetSiteTDKStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetSiteTDKInput, SiteTDK> operation,
                            ConnectionRef connection,
                            Function<I, GetSiteTDKInput> mapInput) {
        if (!"chinaz".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Chinaz connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetSiteTDKResult::new);
    }
}
