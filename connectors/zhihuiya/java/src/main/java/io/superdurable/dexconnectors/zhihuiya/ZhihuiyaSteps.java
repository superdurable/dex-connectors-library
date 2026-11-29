// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zhihuiya;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Zhihuiya. */
public final class ZhihuiyaSteps {
    private ZhihuiyaSteps() {}

    /** Concrete Dex Step input for a GetPatentValuation result. */
    public static final class GetPatentValuationResult
            extends QueryResult<GetPatentValuationOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetPatentValuationResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetPatentValuationOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetPatentValuation query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetPatentValuationInput,
                            GetPatentValuationOutput,
                            GetPatentValuationResult>
                    newGetPatentValuationStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetPatentValuationInput, GetPatentValuationOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetPatentValuationInput> mapInput) {
        if (!"zhihuiya".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Zhihuiya connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetPatentValuationResult::new);
    }
}
