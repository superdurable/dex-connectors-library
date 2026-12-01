// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import static io.superdurable.dexconnectors.trello.CardRecords.*;
import static io.superdurable.dexconnectors.trello.TrelloClient.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.pollingtrigger.TriggerCredentialCalls;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import io.superdurable.dexconnectors.sdk.trigger.TriggerContext;
import io.superdurable.dexconnectors.sdk.trigger.TriggerEvent;

import java.io.IOException;
import java.time.DateTimeException;
import java.time.Duration;
import java.time.Instant;
import java.util.*;
import java.util.stream.Collectors;

final class CardActionFetcher {
    private static final int PAGE_SIZE = 500;
    private static final int MAXIMUM_PAGES = 20;
    private static final List<String> ACTION_TYPES =
            Collections.unmodifiableList(
                    Arrays.asList(
                            "createCard",
                            "copyCard",
                            "convertToCardFromCheckItem",
                            "emailCard",
                            "updateCard",
                            "commentCard",
                            "moveCardToBoard",
                            "deleteCard"));
    private static final Comparator<Action> BY_AGE =
            Comparator.comparing((Action action) -> action.time)
                    .thenComparing(action -> action.key);

    private final TrelloClient client;
    private final Call call;
    private final String board;

    CardActionFetcher(
            TrelloClient client,
            ConnectionRef connection,
            CardChangedTriggerConfiguration configuration) {
        this.client = client;
        call =
                TriggerCredentialCalls.newTriggerCredentialCall(
                        connection,
                        GeneratedTriggerBindings.cardChangedTriggerDefinition().getTrigger());
        board = configuration.boardId;
    }

    Page fetch(TriggerContext context, String token) throws InterruptedException, IOException {
        if (token == null) {
            List<Action> actions = list(context, null, "");
            Instant newest = actions.stream().max(BY_AGE).map(action -> action.time).orElse(null);
            CardActionCursor cursor =
                    CardActionCursor.empty(board).advance(keys(actions), newest, true);
            return new Page(cursor.encode(), Collections.emptyList(), false);
        }
        CardActionCursor cursor;
        try {
            cursor = CardActionCursor.decode(token, board);
        } catch (IOException | DateTimeException | IllegalArgumentException invalid) {
            throw new InvalidCursor();
        }
        Instant watermark = cursor.watermarkTime();
        Instant since =
                watermark == null
                        ? null
                        : watermark.minusSeconds(CardActionCursor.LOOKBACK_SECONDS);
        Set<String> seen = new HashSet<>(cursor.seen);
        List<Action> fresh = walk(context, since);
        fresh.removeIf(
                action ->
                        seen.contains(action.key)
                                || action.key.compareTo(cursor.floor) <= 0
                                || (since != null && action.time.isBefore(since)));
        fresh.sort(BY_AGE);
        boolean hasMore = fresh.size() > PAGE_SIZE;
        if (hasMore) fresh = fresh.subList(0, PAGE_SIZE);
        if (!fresh.isEmpty()) {
            Instant latest = fresh.get(fresh.size() - 1).time;
            if (watermark == null || latest.isAfter(watermark)) watermark = latest;
        }
        CardActionCursor next = cursor.advance(keys(fresh), watermark, !fresh.isEmpty());
        return new Page(
                next.encode(),
                fresh.stream().map(Action::event).collect(Collectors.toList()),
                hasMore);
    }

    private List<Action> walk(TriggerContext context, Instant since)
            throws IOException, InterruptedException {
        List<Action> collected = new ArrayList<>();
        String before = "";
        for (int index = 0; index < MAXIMUM_PAGES; index++) {
            List<Action> page = list(context, since, before);
            collected.addAll(page);
            if (page.size() < PAGE_SIZE) return collected;
            Action oldest = Collections.min(page, Comparator.comparing(action -> action.key));
            if (oldest.payload.actionId.equals(before))
                throw new IOException("Trello action pagination did not advance");
            before = oldest.payload.actionId;
        }
        throw new InvalidCursor();
    }

    private List<Action> list(TriggerContext context, Instant since, String before)
            throws IOException, InterruptedException {
        client.pollQuota.await(context);
        Session session;
        try {
            session = client.startSession(call);
        } catch (SessionFailure unavailable) {
            throw new IOException("Trello cardChanged credentials are unavailable");
        }
        Map<String, List<String>> query = new LinkedHashMap<>();
        parameter(query, "filter", String.join(",", ACTION_TYPES));
        parameter(query, "limit", Integer.toString(PAGE_SIZE));
        parameter(query, "fields", "id,idMemberCreator,type,date,data");
        parameter(query, "memberCreator", "true");
        parameter(query, "memberCreator_fields", "fullName,username");
        if (since != null) parameter(query, "since", CardActionCursor.format(since));
        if (!before.isEmpty()) parameter(query, "before", before);
        String path = "/boards/" + board + "/actions?" + ProviderHttp.encodeQueryValues(query);
        Exchange exchange = client.exchange(session, "GET", path, null, session.deadline);
        if (exchange.status == 429) throw new RateLimited(exchange.retryDelay());
        if (exchange.rejectedCursor) throw new InvalidCursor();
        if (!exchange.successful()) throw new IOException("Trello action history is unavailable");
        if (exchange.body.isNull()) return Collections.emptyList();
        if (!exchange.body.isArray() || exchange.body.size() > PAGE_SIZE)
            throw new IOException("Invalid Trello actions page");
        List<Action> actions = new ArrayList<>();
        try {
            for (JsonNode node : exchange.body) actions.add(Action.decode(node));
        } catch (DateTimeException | IllegalArgumentException invalid) {
            throw new IOException("Invalid action in Trello action history");
        }
        return actions;
    }

    private static void parameter(Map<String, List<String>> query, String name, String value) {
        query.put(name, Collections.singletonList(value));
    }

    private static List<String> keys(List<Action> actions) {
        return actions.stream().map(action -> action.key).collect(Collectors.toList());
    }

    static final class Action {
        final String key;
        final Instant time;
        final CardChangedEvent payload;

        private Action(Instant time, CardChangedEvent payload) {
            this.key = payload.actionId.toLowerCase(Locale.ROOT);
            this.time = time;
            this.payload = payload;
        }

        static Action decode(JsonNode row) {
            ObjectNode action = goFields(row);
            String id = requiredId(text(action, "id"));
            String type = text(action, "type");
            if (!ACTION_TYPES.contains(type))
                throw new IllegalArgumentException("Unrequested action type");
            Instant occurred = instant(Rfc3339NanoTimestamp.fromWire(text(action, "date")));
            ObjectNode data = goFields(action.path("data"));
            ObjectNode card = goFields(data.path("card"));
            JsonNode shortId = card.path("idshort");
            if (!isAbsent(shortId) && (!shortId.isIntegralNumber() || !shortId.canConvertToLong()))
                throw new IllegalArgumentException("Invalid Trello card number");
            JsonNode closed = card.path("closed");
            Boolean isClosed = isAbsent(closed) ? null : bool(card, "closed");
            ActionCard snapshot =
                    new ActionCard(
                            requiredId(text(card, "id")),
                            text(card, "name"),
                            text(card, "shortlink"),
                            shortId.asLong(),
                            text(card, "idlist"),
                            isClosed);
            JsonNode board = data.path("board");
            if (!isAbsent(board)) board = goFields(board);
            ActionList list = listSnapshot(data.path("list"));
            ActionList listBefore = listSnapshot(data.path("listbefore"));
            ActionList listAfter = listSnapshot(data.path("listafter"));
            MemberReference creator = memberSnapshot(action.path("membercreator"));
            JsonNode old = data.path("old");
            if (!isAbsent(old) && !old.isObject())
                throw new IllegalArgumentException("Invalid Trello changed fields");
            List<String> fields = new ArrayList<>();
            if ("updateCard".equals(type)) {
                old.fieldNames().forEachRemaining(fields::add);
                Collections.sort(fields);
            }
            String comment = text(data, "text");
            return new Action(
                    occurred,
                    new CardChangedEvent(
                            text(board, "id"),
                            text(board, "name"),
                            id,
                            type,
                            Rfc3339NanoTimestamp.fromInstant(occurred),
                            text(action, "idmembercreator"),
                            creator,
                            snapshot,
                            list,
                            listBefore,
                            listAfter,
                            fields,
                            "commentCard".equals(type) ? comment : ""));
        }

        TriggerEvent<CardChangedEvent> event() {
            return new TriggerEvent<>(
                    "trello-action-" + key, time.atOffset(java.time.ZoneOffset.UTC), payload);
        }

        private static ActionList listSnapshot(JsonNode raw) {
            if (isAbsent(raw)) return null;
            ObjectNode list = goFields(raw);
            String id = text(list, "id");
            String name = text(list, "name");
            return id.isEmpty() ? null : new ActionList(id, name);
        }

        private static MemberReference memberSnapshot(JsonNode raw) {
            if (isAbsent(raw)) return null;
            ObjectNode creator = goFields(raw);
            MemberReference member =
                    new MemberReference(
                            text(creator, "id"),
                            text(creator, "fullname"),
                            text(creator, "username"));
            return member.id.isEmpty() ? null : member;
        }

        private static ObjectNode goFields(JsonNode raw) {
            requireObject(raw);
            ObjectNode fields = JSON.createObjectNode();
            raw.fields()
                    .forEachRemaining(
                            entry ->
                                    fields.set(
                                            entry.getKey().toLowerCase(Locale.ROOT),
                                            entry.getValue()));
            return fields;
        }
    }

    static final class Page {
        final String token;
        final List<TriggerEvent<CardChangedEvent>> events;
        final boolean hasMore;

        Page(String token, List<TriggerEvent<CardChangedEvent>> events, boolean hasMore) {
            this.token = token;
            this.events = events;
            this.hasMore = hasMore;
        }
    }

    static final class InvalidCursor extends IOException {
        private static final long serialVersionUID = 1L;

        InvalidCursor() {
            super("Trello card action cursor is invalid");
        }
    }

    static final class RateLimited extends IOException {
        private static final long serialVersionUID = 1L;
        final Duration retryAfter;

        RateLimited(Duration retryAfter) {
            super("Trello rate limited card actions");
            this.retryAfter = retryAfter;
        }
    }
}
