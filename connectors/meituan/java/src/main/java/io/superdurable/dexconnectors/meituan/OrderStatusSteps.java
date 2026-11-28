// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.meituan;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Meituan. */
public final class OrderStatusSteps {
    private OrderStatusSteps() {}

    /** Concrete Dex Step input for a QueryOrderStatus result. */
    public static final class QueryOrderStatusResult extends QueryResult<OrderStatusResult> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public QueryOrderStatusResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") OrderStatusResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the QueryOrderStatus query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, QueryOrderStatusInput, OrderStatusResult, QueryOrderStatusResult>
                    newQueryOrderStatusStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<QueryOrderStatusInput, OrderStatusResult> operation,
                            ConnectionRef connection,
                            Function<I, QueryOrderStatusInput> mapInput) {
        if (!"meituan".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Meituan connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                QueryOrderStatusResult::new);
    }
}
