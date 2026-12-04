// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import static io.superdurable.dexconnectors.freshdesk.FreshdeskClient.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;

import java.time.DateTimeException;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;

final class TicketQueries {
    private TicketQueries() {}

    static final class Get extends Read<GetTicketInput, TicketDetails> {
        Get(FreshdeskClient client) {
            super(client, "getTicket", new TicketDetails(TicketRecords.EMPTY, null, null, false));
        }

        @Override
        public QueryAttempt<TicketDetails> invoke(Call call, GetTicketInput input)
                throws InterruptedException {
            if (input == null
                    || input.ticketId <= 0
                    || input.conversationLimit < 0
                    || input.conversationLimit > 20)
                return defect(
                        "A positive ticket ID and a conversation limit of 0 through 20 are"
                                + " required");
            Session session;
            try {
                session = client.startSession(call);
            } catch (SessionFailure failure) {
                return sessionFailure(failure);
            }
            long id = input.ticketId;
            String path = "/tickets/" + id;
            Exchange reply = get(session, path + "?include=requester");
            Receipt receipt = receipt(call, id, reply, session);
            if (!reply.successful()) return failed(reply, receipt, true);
            Ticket ticket;
            TicketRequester requester;
            try {
                ticket = TicketRecords.ticket(reply.body, id, false);
                requester = TicketRecords.requester(reply.body, ticket.requesterId);
            } catch (DateTimeException | IllegalArgumentException invalid) {
                return invalidResponse(receipt);
            }
            int limit = input.conversationLimit == 0 ? 10 : input.conversationLimit;
            Exchange conversations = get(session, path + "/conversations?page=1&per_page=" + limit);
            receipt = receipt(call, id, conversations, session);
            if (!conversations.successful()) return failed(conversations, receipt, true);
            try {
                TicketDetails value =
                        new TicketDetails(
                                ticket,
                                requester,
                                TicketRecords.conversations(conversations.body, limit),
                                conversations.hasNextPage());
                return QueryAttempt.branch("found", value, receipt);
            } catch (DateTimeException | IllegalArgumentException invalid) {
                return invalidResponse(receipt);
            }
        }
    }

    static final class Search extends Read<SearchTicketsInput, SearchTicketsOutput> {
        private static final SearchTicketsOutput EMPTY = new SearchTicketsOutput(null, 0, 0);

        Search(FreshdeskClient client) {
            super(client, "searchTickets", EMPTY);
        }

        @Override
        public QueryAttempt<SearchTicketsOutput> invoke(Call call, SearchTicketsInput input)
                throws InterruptedException {
            String query;
            try {
                if (input == null
                        || input.page < 0
                        || input.page > 10
                        || (!input.requesterEmail.isEmpty()
                                && !TicketFilters.validEmail(input.requesterEmail)))
                    return defect("Invalid Freshdesk requester email or page");
                query = TicketFilters.query(input);
            } catch (DateTimeException | IllegalArgumentException invalid) {
                return defect("Invalid Freshdesk ticket filters");
            }
            Session session;
            try {
                session = client.startSession(call);
            } catch (SessionFailure failure) {
                return sessionFailure(failure);
            }
            Set<Long> requesterIds = null;
            if (!input.requesterEmail.isEmpty()) {
                String parameters =
                        ProviderHttp.encodeQueryValues(
                                Collections.singletonMap(
                                        "email", Collections.singletonList(input.requesterEmail)));
                Exchange contacts = get(session, "/contacts?" + parameters);
                Receipt receipt = receipt(call, 0, contacts, session);
                if (!contacts.successful()) return failed(contacts, receipt, false);
                try {
                    requesterIds = TicketRecords.contactIds(contacts.body, input.requesterEmail);
                } catch (IllegalArgumentException invalid) {
                    return invalidResponse(receipt);
                }
                if (requesterIds.isEmpty()) return QueryAttempt.branch("searched", EMPTY, receipt);
            }
            int page = input.page == 0 ? 1 : input.page;
            Map<String, java.util.List<String>> parameters = new LinkedHashMap<>();
            parameters.put("page", Collections.singletonList(Integer.toString(page)));
            parameters.put("query", Collections.singletonList("\"" + query + "\""));
            Exchange reply =
                    get(session, "/search/tickets?" + ProviderHttp.encodeQueryValues(parameters));
            Receipt receipt = receipt(call, 0, reply, session);
            if (!reply.successful()) return failed(reply, receipt, false);
            try {
                return QueryAttempt.branch(
                        "searched",
                        TicketRecords.searchPage(reply.body, page, requesterIds),
                        receipt);
            } catch (DateTimeException | IllegalArgumentException invalid) {
                return invalidResponse(receipt);
            }
        }
    }

    private abstract static class Read<I, O> implements Query<I, O> {
        final FreshdeskClient client;
        private final String operation;
        private final O empty;
        private final QueryDefinition definition;

        Read(FreshdeskClient client, String operation, O empty) {
            this.client = client;
            this.operation = operation;
            this.empty = empty;
            definition = queryDefinition(operation);
        }

        @Override
        public QueryDefinition definition() {
            return definition;
        }

        final Exchange get(Session session, String path) throws InterruptedException {
            return client.exchange(session, "GET", path, null, session.deadline);
        }

        final QueryAttempt<O> failed(Exchange exchange, Receipt receipt, boolean notFound) {
            Failure failure = exchange.failure(operation);
            if (exchange.shouldRetry()) return QueryAttempt.retry(failure, exchange.retryDelay());
            String branch = "providerRejected";
            if (exchange.readError == FailureKind.LOCAL_DEFECT) branch = "defect";
            else if (exchange.readError != null) branch = "invalidResponse";
            else if (notFound && exchange.status == 404) branch = "notFound";
            return QueryAttempt.branch(branch, empty, receipt, failure);
        }

        final QueryAttempt<O> sessionFailure(SessionFailure failure) {
            Failure cause = FreshdeskClient.failure(operation, failure.kind, failure.getMessage());
            return failure.branch.isEmpty()
                    ? QueryAttempt.retry(cause)
                    : QueryAttempt.branch(failure.branch, empty, Receipt.empty(), cause);
        }

        final QueryAttempt<O> defect(String message) {
            return QueryAttempt.branch(
                    "defect",
                    empty,
                    Receipt.empty(),
                    failure(operation, FailureKind.VALIDATION, message));
        }

        final QueryAttempt<O> invalidResponse(Receipt receipt) {
            return QueryAttempt.branch(
                    "invalidResponse",
                    empty,
                    receipt,
                    failure(
                            operation,
                            FailureKind.PROTOCOL,
                            "Freshdesk returned invalid ticket data"));
        }
    }
}
