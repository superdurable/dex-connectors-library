// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xingyapi;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for XingyAPI. */
public final class XingyAPISteps {
    private XingyAPISteps() {}

    /** Concrete Dex Step input for a GetInstanceOnlineStatus result. */
    public static final class GetInstanceOnlineStatusResult
            extends QueryResult<GetInstanceOnlineStatusOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetInstanceOnlineStatusResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetInstanceOnlineStatusOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the GetInstanceOnlineStatus query to a named connection and configure its branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetInstanceOnlineStatusInput,
                            GetInstanceOnlineStatusOutput,
                            GetInstanceOnlineStatusResult>
                    newGetInstanceOnlineStatusStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetInstanceOnlineStatusInput, GetInstanceOnlineStatusOutput>
                                    operation,
                            ConnectionRef connection,
                            Function<I, GetInstanceOnlineStatusInput> mapInput) {
        if (!"xingyapi".equals(connection.getProvider())) {
            throw new IllegalArgumentException("XingyAPI connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetInstanceOnlineStatusResult::new);
    }
}
