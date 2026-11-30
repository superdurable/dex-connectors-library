// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oppo;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Oppo. */
public final class OppoSteps {
    private OppoSteps() {}

    /** Concrete Dex Step input for a GetPushQuota result. */
    public static final class GetPushQuotaResult extends QueryResult<GetPushQuotaOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetPushQuotaResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetPushQuotaOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetPushQuota query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetPushQuotaInput, GetPushQuotaOutput, GetPushQuotaResult>
                    newGetPushQuotaStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetPushQuotaInput, GetPushQuotaOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetPushQuotaInput> mapInput) {
        if (!"oppo".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Oppo connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetPushQuotaResult::new);
    }
}
