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

    /** Routed Freshdesk createTicket result. */
    public static final class CreateTicketResult extends MutationResult<CreateTicketOutput> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public CreateTicketResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CreateTicketOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind createTicket to the supplied Freshdesk connection and application Step identity. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateTicketInput, CreateTicketOutput, CreateTicketResult>
                    newCreateTicketStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateTicketInput, CreateTicketOutput> mutation,
                            ConnectionRef connection,
                            Function<I, CreateTicketInput> mapInput) {
        requireProvider(connection);
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                mutation,
                connection,
                mapInput,
                CreateTicketResult::new);
    }

    /** Routed Freshdesk updateTicket result. */
    public static final class UpdateTicketResult extends MutationResult<UpdateTicketOutput> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public UpdateTicketResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") UpdateTicketOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind updateTicket to the supplied Freshdesk connection and application Step identity. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateTicketInput, UpdateTicketOutput, UpdateTicketResult>
                    newUpdateTicketStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateTicketInput, UpdateTicketOutput> mutation,
                            ConnectionRef connection,
                            Function<I, UpdateTicketInput> mapInput) {
        requireProvider(connection);
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                mutation,
                connection,
                mapInput,
                UpdateTicketResult::new);
    }

    /** Routed Freshdesk addNote result. */
    public static final class AddNoteResult extends MutationResult<AddNoteOutput> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public AddNoteResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AddNoteOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind addNote to the supplied Freshdesk connection and application Step identity. */
    public static <I>
            MutationStep.ConfigBuilder<I, AddNoteInput, AddNoteOutput, AddNoteResult>
                    newAddNoteStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<AddNoteInput, AddNoteOutput> mutation,
                            ConnectionRef connection,
                            Function<I, AddNoteInput> mapInput) {
        requireProvider(connection);
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                mutation,
                connection,
                mapInput,
                AddNoteResult::new);
    }

    private static void requireProvider(ConnectionRef connection) {
        if (!"freshdesk".equals(connection.getProvider()))
            throw new IllegalArgumentException("Freshdesk connection provider differs");
    }
}
