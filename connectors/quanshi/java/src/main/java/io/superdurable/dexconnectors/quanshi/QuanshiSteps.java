// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.quanshi;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Quanshi. */
public final class QuanshiSteps {
    private QuanshiSteps() {}

    /** Concrete Dex Step input for a ListRooms result. */
    public static final class ListRoomsResult extends QueryResult<ListRoomsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListRoomsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListRoomsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListRooms query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListRoomsInput, ListRoomsOutput, ListRoomsResult>
                    newListRoomsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListRoomsInput, ListRoomsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListRoomsInput> mapInput) {
        if (!"quanshi".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Quanshi connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListRoomsResult::new);
    }
}
