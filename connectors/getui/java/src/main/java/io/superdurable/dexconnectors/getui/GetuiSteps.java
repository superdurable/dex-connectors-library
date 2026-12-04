// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.getui;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Getui. */
public final class GetuiSteps {
    private GetuiSteps() {}

    /** Concrete Dex Step input for a GetDailyPushReport result. */
    public static final class GetDailyPushReportResult
            extends QueryResult<GetDailyPushReportOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetDailyPushReportResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetDailyPushReportOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetDailyPushReport query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetDailyPushReportInput,
                            GetDailyPushReportOutput,
                            GetDailyPushReportResult>
                    newGetDailyPushReportStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetDailyPushReportInput, GetDailyPushReportOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetDailyPushReportInput> mapInput) {
        if (!"getui".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Getui connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetDailyPushReportResult::new);
    }
}
