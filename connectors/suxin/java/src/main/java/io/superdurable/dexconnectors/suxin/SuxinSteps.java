// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.suxin;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Suxin. */
public final class SuxinSteps {
    private SuxinSteps() {}

    /** Concrete Dex Step input for a ListOrganizations result. */
    public static final class ListOrganizationsResult extends QueryResult<ListOrganizationsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListOrganizationsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListOrganizationsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListOrganizations query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListOrganizationsInput,
                            ListOrganizationsOutput,
                            ListOrganizationsResult>
                    newListOrganizationsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListOrganizationsInput, ListOrganizationsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListOrganizationsInput> mapInput) {
        if (!"suxin".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Suxin connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListOrganizationsResult::new);
    }
}
