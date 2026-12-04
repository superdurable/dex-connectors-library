// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tianapi;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for TianAPI. */
public final class HolidayStatusSteps {
    private HolidayStatusSteps() {}

    /** Concrete Dex Step input for a GetHolidayStatus result. */
    public static final class GetHolidayStatusResult extends QueryResult<GetHolidayStatusOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetHolidayStatusResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetHolidayStatusOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetHolidayStatus query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetHolidayStatusInput,
                            GetHolidayStatusOutput,
                            GetHolidayStatusResult>
                    newGetHolidayStatusStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetHolidayStatusInput, GetHolidayStatusOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetHolidayStatusInput> mapInput) {
        if (!"tianapi".equals(connection.getProvider())) {
            throw new IllegalArgumentException("TianAPI connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetHolidayStatusResult::new);
    }
}
