// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.okki;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Okki. */
public final class OkkiSteps {
    private OkkiSteps() {}

    /** Concrete Dex Step input for a ListCustomerFields result. */
    public static final class ListCustomerFieldsResult extends QueryResult<CustomerFields> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListCustomerFieldsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CustomerFields value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListCustomerFields query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListCustomerFieldsInput, CustomerFields, ListCustomerFieldsResult>
                    newListCustomerFieldsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListCustomerFieldsInput, CustomerFields> operation,
                            ConnectionRef connection,
                            Function<I, ListCustomerFieldsInput> mapInput) {
        if (!"okki".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Okki connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListCustomerFieldsResult::new);
    }
}
