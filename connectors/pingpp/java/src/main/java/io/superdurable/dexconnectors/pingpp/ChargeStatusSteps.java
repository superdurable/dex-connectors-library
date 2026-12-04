// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pingpp;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for PingPP. */
public final class ChargeStatusSteps {
    private ChargeStatusSteps() {}

    /** Concrete Dex Step input for a GetChargeStatus result. */
    public static final class GetChargeStatusResult extends QueryResult<GetChargeStatusOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetChargeStatusResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetChargeStatusOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetChargeStatus query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetChargeStatusInput, GetChargeStatusOutput, GetChargeStatusResult>
                    newGetChargeStatusStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetChargeStatusInput, GetChargeStatusOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetChargeStatusInput> mapInput) {
        if (!"pingpp".equals(connection.getProvider())) {
            throw new IllegalArgumentException("PingPP connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetChargeStatusResult::new);
    }
}
