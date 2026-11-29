// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.taosdata;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for TDengine. */
public final class MetadataSteps {
    private MetadataSteps() {}

    /** Concrete Dex Step input for a ListDatabases result. */
    public static final class ListDatabasesResult extends QueryResult<ListDatabasesOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListDatabasesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListDatabasesOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListDatabases query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListDatabasesInput, ListDatabasesOutput, ListDatabasesResult>
                    newListDatabasesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListDatabasesInput, ListDatabasesOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListDatabasesInput> mapInput) {
        if (!"taosdata".equals(connection.getProvider())) {
            throw new IllegalArgumentException("TDengine connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListDatabasesResult::new);
    }
}
