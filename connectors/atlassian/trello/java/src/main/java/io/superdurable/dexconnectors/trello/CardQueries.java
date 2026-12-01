// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import static io.superdurable.dexconnectors.trello.TrelloClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;

import java.time.DateTimeException;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

final class CardQueries {
    private CardQueries() {}

    static String cardPath(String id) {
        Map<String, List<String>> parameters = new LinkedHashMap<>();
        parameter(parameters, "fields", CardRecords.SUMMARY_FIELDS + ",desc");
        parameter(parameters, "members", "true");
        parameter(parameters, "member_fields", "fullName,username");
        parameter(parameters, "list", "true");
        return "/cards/" + id + "?" + ProviderHttp.encodeQueryValues(parameters);
    }

    static Card decodeDetail(JsonNode document, String id) {
        Card card = CardRecords.decodeCard(document, true);
        if (!card.id.equalsIgnoreCase(id))
            throw new IllegalArgumentException("Trello returned another card");
        return card;
    }

    static final class Get extends Read<GetCardInput, Card> {
        Get(TrelloClient client) {
            super(client, "getCard", CardRecords.EMPTY);
        }

        @Override
        public QueryAttempt<Card> invoke(Call call, GetCardInput input)
                throws InterruptedException {
            String id = input == null ? "" : input.cardId.trim();
            if (!CardRecords.validId(id)) return defect("cardId must be a 24-character Trello ID");
            return read(call, id, cardPath(id), "found", body -> decodeDetail(body, id));
        }
    }

    static final class ListPage extends Read<ListCardsInput, ListCardsOutput> {
        ListPage(TrelloClient client) {
            super(client, "listCards", new ListCardsOutput(null, 0, ""));
        }

        @Override
        public QueryAttempt<ListCardsOutput> invoke(Call call, ListCardsInput input)
                throws InterruptedException {
            ListRequest request;
            try {
                request = new ListRequest(input);
            } catch (DateTimeException | IllegalArgumentException invalid) {
                return defect("Invalid Trello card source, page, or due filter");
            }
            return read(call, "", request.path, "listed", request::decode);
        }
    }

    private abstract static class Read<I, O> implements Query<I, O> {
        private final TrelloClient client;
        private final QueryDefinition definition;
        private final String operation;
        private final O empty;

        Read(TrelloClient client, String operation, O empty) {
            this.client = client;
            this.definition = queryDefinition(operation);
            this.operation = operation;
            this.empty = empty;
        }

        @Override
        public final QueryDefinition definition() {
            return definition;
        }

        final QueryAttempt<O> read(
                Call call,
                String id,
                String path,
                String branch,
                java.util.function.Function<JsonNode, O> decode)
                throws InterruptedException {
            Session session;
            try {
                session = client.startSession(call);
            } catch (SessionFailure problem) {
                Failure failure = failure(operation, problem.kind, problem.getMessage());
                return problem.branch.isEmpty()
                        ? QueryAttempt.retry(failure)
                        : QueryAttempt.branch(problem.branch, empty, Receipt.empty(), failure);
            }
            Exchange exchange = client.exchange(session, "GET", path, null, session.deadline);
            Receipt receipt = receipt(call, id, exchange, session);
            if (!exchange.successful()) {
                Failure failure = exchange.readFailure(operation);
                if (exchange.shouldRetryRead()) {
                    return QueryAttempt.retry(failure, exchange.readRetryDelay());
                }
                String route = exchange.status == 404 ? "notFound" : "providerRejected";
                if (exchange.readError == FailureKind.LOCAL_DEFECT) route = "defect";
                else if (exchange.status < 400 || exchange.status >= 500) route = "invalidResponse";
                return QueryAttempt.branch(route, empty, receipt, failure);
            }
            try {
                return QueryAttempt.branch(branch, decode.apply(exchange.body), receipt);
            } catch (DateTimeException | IllegalArgumentException invalid) {
                return QueryAttempt.branch(
                        "invalidResponse",
                        empty,
                        receipt,
                        failure(
                                operation,
                                FailureKind.PROTOCOL,
                                "Trello returned invalid card data"));
            }
        }

        final QueryAttempt<O> defect(String message) {
            return QueryAttempt.branch(
                    "defect",
                    empty,
                    Receipt.empty(),
                    failure(operation, FailureKind.VALIDATION, message));
        }
    }

    private static final class ListRequest {
        final String path;
        final int size;
        final Instant beforeDue;
        final Instant afterDue;
        final Boolean hasDueDate;
        final Boolean isDueComplete;

        ListRequest(ListCardsInput input) {
            if (input == null) throw new IllegalArgumentException("List input is required");
            String board = input.boardId.trim();
            String list = input.listId.trim();
            if (board.isEmpty() == list.isEmpty())
                throw new IllegalArgumentException("Supply one source");
            String source =
                    board.isEmpty()
                            ? "/lists/" + CardRecords.requiredId(list)
                            : "/boards/" + CardRecords.requiredId(board);
            String status = input.status.isEmpty() ? "open" : input.status;
            if (!"open".equals(status) && !"closed".equals(status) && !"all".equals(status))
                throw new IllegalArgumentException("Invalid archive filter");
            size = input.pageSize == 0 ? 50 : input.pageSize;
            if (size < 1 || size > 100) throw new IllegalArgumentException("Invalid page size");
            beforeDue = CardRecords.instant(input.dueBefore);
            afterDue = CardRecords.instant(input.dueAfter);
            hasDueDate = input.hasDueDate;
            isDueComplete = input.isDueComplete;
            if ((beforeDue != null || afterDue != null) && Boolean.FALSE.equals(hasDueDate))
                throw new IllegalArgumentException("A due range requires a due date");
            if (beforeDue != null && afterDue != null && !afterDue.isBefore(beforeDue))
                throw new IllegalArgumentException("Invalid due date range");
            Map<String, List<String>> parameters = new LinkedHashMap<>();
            parameter(parameters, "filter", status);
            parameter(parameters, "fields", CardRecords.SUMMARY_FIELDS);
            parameter(parameters, "limit", Integer.toString(size));
            parameter(parameters, "sort", "-id");
            String cursor = input.before.trim();
            if (!cursor.isEmpty()) parameter(parameters, "before", CardRecords.requiredId(cursor));
            path = source + "/cards?" + ProviderHttp.encodeQueryValues(parameters);
        }

        ListCardsOutput decode(JsonNode document) {
            if (!document.isArray() || document.size() > size)
                throw new IllegalArgumentException("Invalid Trello page");
            List<Card> cards = new ArrayList<>();
            String oldest = "";
            for (JsonNode item : document) {
                Card card = CardRecords.decodeCard(item, false);
                if (oldest.isEmpty()
                        || card.id
                                        .toLowerCase(Locale.ROOT)
                                        .compareTo(oldest.toLowerCase(Locale.ROOT))
                                < 0) oldest = card.id;
                if (accepts(card)) cards.add(card);
            }
            return new ListCardsOutput(
                    cards, document.size(), document.size() == size ? oldest : "");
        }

        boolean accepts(Card card) {
            if (hasDueDate != null && hasDueDate.booleanValue() != (card.due != null)) return false;
            if (isDueComplete != null && isDueComplete.booleanValue() != card.isDueComplete)
                return false;
            Instant due = CardRecords.instant(card.due);
            return (beforeDue == null || (due != null && due.isBefore(beforeDue)))
                    && (afterDue == null || (due != null && !due.isBefore(afterDue)));
        }
    }

    private static void parameter(Map<String, List<String>> parameters, String name, String value) {
        parameters.put(name, Collections.singletonList(value));
    }
}
