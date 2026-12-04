// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidibird;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for KuaidiBird. */
public final class TrackingSteps {
    private TrackingSteps() {}

    /** Concrete Dex Step input for a QueryTracking result. */
    public static final class QueryTrackingResult extends QueryResult<QueryTrackingOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public QueryTrackingResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") QueryTrackingOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the QueryTracking query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, QueryTrackingInput, QueryTrackingOutput, QueryTrackingResult>
                    newQueryTrackingStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<QueryTrackingInput, QueryTrackingOutput> operation,
                            ConnectionRef connection,
                            Function<I, QueryTrackingInput> mapInput) {
        if (!"kuaidibird".equals(connection.getProvider())) {
            throw new IllegalArgumentException("KuaidiBird connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                QueryTrackingResult::new);
    }
}
