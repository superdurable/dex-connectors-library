// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.polyv;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Polyv. */
public final class ChannelSteps {
    private ChannelSteps() {}

    /** Concrete Dex Step input for a ListChannels result. */
    public static final class ListChannelsResult extends QueryResult<ListChannelsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListChannelsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListChannelsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListChannels query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListChannelsInput, ListChannelsOutput, ListChannelsResult>
                    newListChannelsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListChannelsInput, ListChannelsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListChannelsInput> mapInput) {
        if (!"polyv".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Polyv connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListChannelsResult::new);
    }
}
