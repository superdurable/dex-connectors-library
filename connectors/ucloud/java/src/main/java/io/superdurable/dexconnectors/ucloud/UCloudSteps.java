// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.ucloud;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for UCloud. */
public final class UCloudSteps {
    private UCloudSteps() {}

    /** Concrete Dex Step input for a GetRegion result. */
    public static final class GetRegionResult extends QueryResult<GetRegionOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetRegionResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetRegionOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetRegion query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetRegionInput, GetRegionOutput, GetRegionResult>
                    newGetRegionStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetRegionInput, GetRegionOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetRegionInput> mapInput) {
        if (!"ucloud".equals(connection.getProvider())) {
            throw new IllegalArgumentException("UCloud connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetRegionResult::new);
    }
}
