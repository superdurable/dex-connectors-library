// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.udesk;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Udesk. */
public final class UdeskSteps {
    private UdeskSteps() {}

    /** Concrete Dex Step input for a ListTicketStatuses result. */
    public static final class ListTicketStatusesResult
            extends QueryResult<ListTicketStatusesOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListTicketStatusesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListTicketStatusesOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListTicketStatuses query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListTicketStatusesInput,
                            ListTicketStatusesOutput,
                            ListTicketStatusesResult>
                    newListTicketStatusesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListTicketStatusesInput, ListTicketStatusesOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListTicketStatusesInput> mapInput) {
        if (!"udesk".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Udesk connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListTicketStatusesResult::new);
    }
}
