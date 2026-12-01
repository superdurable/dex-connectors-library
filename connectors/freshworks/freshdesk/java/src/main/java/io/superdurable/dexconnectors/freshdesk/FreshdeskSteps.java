// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Typed Dex Step factories for Freshdesk operations. */
public final class FreshdeskSteps {
    private FreshdeskSteps() {}

    /** Routed Freshdesk getTicket result. */
    public static final class GetTicketResult extends QueryResult<TicketDetails> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public GetTicketResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TicketDetails value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind getTicket to the supplied Freshdesk connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetTicketInput, TicketDetails, GetTicketResult>
                    newGetTicketStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetTicketInput, TicketDetails> query,
                            ConnectionRef connection,
                            Function<I, GetTicketInput> mapInput) {
        requireProvider(connection);
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                GetTicketResult::new);
    }

    /** Routed Freshdesk searchTickets result. */
    public static final class SearchTicketsResult extends QueryResult<SearchTicketsOutput> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public SearchTicketsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SearchTicketsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind searchTickets to the supplied Freshdesk connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, SearchTicketsInput, SearchTicketsOutput, SearchTicketsResult>
                    newSearchTicketsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchTicketsInput, SearchTicketsOutput> query,
                            ConnectionRef connection,
                            Function<I, SearchTicketsInput> mapInput) {
        requireProvider(connection);
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                SearchTicketsResult::new);
    }

    private static void requireProvider(ConnectionRef connection) {
        if (!"freshdesk".equals(connection.getProvider()))
            throw new IllegalArgumentException("Freshdesk connection provider differs");
    }
}
