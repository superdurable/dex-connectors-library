// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Mailgun. */
public final class MailgunSteps {
    private MailgunSteps() {}

    /** Concrete Dex Step input for a GetEvents result. */
    public static final class GetEventsResult extends QueryResult<EventsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetEventsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EventsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetEvents query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetEventsInput, EventsOutput, GetEventsResult>
                    newGetEventsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetEventsInput, EventsOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetEventsInput> mapInput) {
        if (!"mailgun".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Mailgun connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetEventsResult::new);
    }

    /** Concrete Dex Step input for a ListDomains result. */
    public static final class ListDomainsResult extends QueryResult<DomainsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListDomainsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DomainsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListDomains query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListDomainsInput, DomainsOutput, ListDomainsResult>
                    newListDomainsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListDomainsInput, DomainsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListDomainsInput> mapInput) {
        if (!"mailgun".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Mailgun connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListDomainsResult::new);
    }

    /** Concrete Dex Step input for a SendMessage result. */
    public static final class SendMessageResult extends MutationResult<SentMessage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SendMessageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SentMessage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the SendMessage mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, SendMessageInput, SentMessage, SendMessageResult>
                    newSendMessageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SendMessageInput, SentMessage> operation,
                            ConnectionRef connection,
                            Function<I, SendMessageInput> mapInput) {
        if (!"mailgun".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Mailgun connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SendMessageResult::new);
    }
}
