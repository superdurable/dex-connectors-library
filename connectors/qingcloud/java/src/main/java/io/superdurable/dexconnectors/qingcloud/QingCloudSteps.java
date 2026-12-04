// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qingcloud;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for QingCloud. */
public final class QingCloudSteps {
    private QingCloudSteps() {}

    /** Concrete Dex Step input for a DescribeZones result. */
    public static final class DescribeZonesResult extends QueryResult<ZonesPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DescribeZonesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ZonesPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DescribeZones query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, DescribeZonesInput, ZonesPage, DescribeZonesResult>
                    newDescribeZonesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<DescribeZonesInput, ZonesPage> operation,
                            ConnectionRef connection,
                            Function<I, DescribeZonesInput> mapInput) {
        if (!"qingcloud".equals(connection.getProvider())) {
            throw new IllegalArgumentException("QingCloud connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DescribeZonesResult::new);
    }
}
