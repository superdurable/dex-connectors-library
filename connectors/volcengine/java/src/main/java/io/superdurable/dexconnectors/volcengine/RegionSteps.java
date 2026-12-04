// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.volcengine;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Volcengine. */
public final class RegionSteps {
    private RegionSteps() {}

    /** Concrete Dex Step input for a DescribeRegions result. */
    public static final class DescribeRegionsResult extends QueryResult<DescribeRegionsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DescribeRegionsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DescribeRegionsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DescribeRegions query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, DescribeRegionsInput, DescribeRegionsOutput, DescribeRegionsResult>
                    newDescribeRegionsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<DescribeRegionsInput, DescribeRegionsOutput> operation,
                            ConnectionRef connection,
                            Function<I, DescribeRegionsInput> mapInput) {
        if (!"volcengine".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Volcengine connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DescribeRegionsResult::new);
    }
}
