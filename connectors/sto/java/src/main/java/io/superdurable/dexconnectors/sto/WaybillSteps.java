// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sto;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for STO. */
public final class WaybillSteps {
    private WaybillSteps() {}

    /** Concrete Dex Step input for a QueryWaybillTrace result. */
    public static final class QueryWaybillTraceResult extends QueryResult<WaybillTrace> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public QueryWaybillTraceResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") WaybillTrace value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the QueryWaybillTrace query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, QueryWaybillTraceInput, WaybillTrace, QueryWaybillTraceResult>
                    newQueryWaybillTraceStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<QueryWaybillTraceInput, WaybillTrace> operation,
                            ConnectionRef connection,
                            Function<I, QueryWaybillTraceInput> mapInput) {
        if (!"sto".equals(connection.getProvider())) {
            throw new IllegalArgumentException("STO connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                QueryWaybillTraceResult::new);
    }
}
