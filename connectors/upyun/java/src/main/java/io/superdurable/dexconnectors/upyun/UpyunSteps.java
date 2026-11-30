// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.upyun;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Upyun. */
public final class UpyunSteps {
    private UpyunSteps() {}

    /** Concrete Dex Step input for a GetServiceUsage result. */
    public static final class GetServiceUsageResult extends QueryResult<GetServiceUsageOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetServiceUsageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetServiceUsageOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetServiceUsage query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetServiceUsageInput, GetServiceUsageOutput, GetServiceUsageResult>
                    newGetServiceUsageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetServiceUsageInput, GetServiceUsageOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetServiceUsageInput> mapInput) {
        if (!"upyun".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Upyun connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetServiceUsageResult::new);
    }
}
