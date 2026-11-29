// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.submail;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Submail. */
public final class SubmailSteps {
    private SubmailSteps() {}

    /** Concrete Dex Step input for a GetSMSBalance result. */
    public static final class GetSMSBalanceResult extends QueryResult<SMSBalance> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetSMSBalanceResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SMSBalance value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetSMSBalance query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetSMSBalanceInput, SMSBalance, GetSMSBalanceResult>
                    newGetSMSBalanceStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetSMSBalanceInput, SMSBalance> operation,
                            ConnectionRef connection,
                            Function<I, GetSMSBalanceInput> mapInput) {
        if (!"submail".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Submail connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetSMSBalanceResult::new);
    }
}
