// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import static io.superdurable.dexconnectors.trello.TrelloClient.JSON;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.trigger.TriggerContext;
import io.superdurable.dexconnectors.sdk.trigger.TriggerEvent;

import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.net.URI;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Paths;
import java.security.MessageDigest;
import java.time.Duration;
import java.time.Instant;
import java.util.*;
import java.util.stream.Collectors;

class CardActionFetcherTest {
    static final String BOARD = "6512f0a1c2d3e4f5a6b70001";
    static final String API_KEY = ConnectorConformanceTest.API_KEY;
    static final String TOKEN = ConnectorConformanceTest.TOKEN;
    static final String AUTHORIZATION =
            "OAuth oauth_consumer_key=\"" + API_KEY + "\", oauth_token=\"" + TOKEN + "\"";

    @Test
    void replaysGoRequestsCursorsAndEvents() throws Exception {
        JsonNode fixture = fixture();
        for (JsonNode scenario : fixture.required("scenarios")) {
            Board provider = new Board();
            String board = fixture.required("boardId").asText();
            CardActionFetcher fetcher =
                    new CardActionFetcher(
                            client(provider),
                            new ConnectionRef("trello", "trello"),
                            new CardChangedTriggerConfiguration(board));
            List<JsonNode> actions = new ArrayList<>();
            if (scenario.has("bulk")) actions.addAll(bulk(scenario.get("bulk")));
            else scenario.required("actions").forEach(actions::add);
            String previous = null;
            for (JsonNode step : scenario.required("steps")) {
                provider.visible = actions.subList(0, step.required("visibleCount").asInt());
                String token =
                        "seed".equals(step.required("operation").asText())
                                ? null
                                : step.path("cursor").asText(previous);
                CardActionFetcher.Page page = fetcher.fetch(new TriggerContext(), token);
                assertEquals(
                        step.required("requests"),
                        JSON.valueToTree(provider.requests),
                        scenario.toString());
                provider.requests.clear();
                assertEquals(step.path("hasMorePages").asBoolean(false), page.hasMore);
                if (step.has("nextSha256")) {
                    assertEquals(step.get("nextSha256").asText(), hash(page.token));
                    assertEquals(step.path("eventCount").asInt(), page.events.size());
                    if (step.has("eventIdsSha256")) {
                        String ids =
                                page.events.stream()
                                        .map(TriggerEvent::getId)
                                        .collect(Collectors.joining("\n"));
                        assertEquals(step.get("eventIdsSha256").asText(), hash(ids));
                    }
                } else {
                    assertEquals(step.required("next").asText(), page.token);
                    ArrayNode actual = JSON.createArrayNode();
                    page.events.forEach(event -> actual.add(eventJson(event)));
                    assertEquals(
                            step.has("events") ? step.get("events") : JSON.createArrayNode(),
                            JSON.readTree(actual.toString()));
                }
                previous = page.token;
            }
        }
    }

    @Test
    void replaysGoCursorAndActionDecoding() throws Exception {
        JsonNode fixture = fixture();
        String board = fixture.required("boardId").asText();
        for (JsonNode row : fixture.required("cursorCases")) {
            if (row.get("valid").asBoolean()) {
                assertEquals(
                        row.required("encoded").asText(),
                        CardActionCursor.decode(row.required("token").asText(), board).encode());
            } else
                assertThrows(
                        Exception.class,
                        () -> CardActionCursor.decode(row.required("token").asText(), board));
        }
        for (JsonNode row : fixture.required("actionCases")) {
            if (row.required("valid").asBoolean()) {
                assertEquals(
                        row.required("event"),
                        JSON.readTree(
                                eventJson(CardActionFetcher.Action.decode(row.get("raw")).event())
                                        .toString()));
            } else
                assertThrows(
                        IllegalArgumentException.class,
                        () -> CardActionFetcher.Action.decode(row.get("raw")));
        }
    }

    @Test
    void distinguishesLimitCursorRejectionAndOtherFailures() throws Exception {
        TriggerContext context = new TriggerContext();
        Queue<ProviderHttpResponse> responses =
                new ArrayDeque<>(
                        Arrays.asList(
                                reply(429, "rate limit", null),
                                reply(429, "rate limit", "17"),
                                reply(400, "invalid SINCE", null),
                                reply(404, "not found", null),
                                reply(400, "before " + API_KEY, null)));
        CardActionFetcher fetcher =
                new CardActionFetcher(
                        client(request -> responses.remove()),
                        new ConnectionRef("trello", "trello"),
                        new CardChangedTriggerConfiguration("AbCd1234"));
        String cursor = CardActionCursor.empty("AbCd1234").encode();
        for (int delay : new int[] {10, 17}) {
            CardActionFetcher.RateLimited error =
                    assertThrows(
                            CardActionFetcher.RateLimited.class,
                            () -> fetcher.fetch(context, cursor));
            assertEquals(Duration.ofSeconds(delay), error.retryAfter);
        }
        assertThrows(CardActionFetcher.InvalidCursor.class, () -> fetcher.fetch(context, cursor));
        for (int index = 0; index < 2; index++) {
            IOException error =
                    assertThrows(IOException.class, () -> fetcher.fetch(context, cursor));
            assertEquals(IOException.class, error.getClass());
        }
    }

    static TrelloClient client(ProviderHttpTransport transport) {
        return new TrelloClient(
                "https://api.trello.com/1",
                0,
                call -> new TrelloCredentials(new SecretString(API_KEY), new SecretString(TOKEN)),
                transport);
    }

    static JsonNode fixture() throws IOException {
        return JSON.readTree(
                Paths.get("../typescript/test/fixtures/go-card-changed-cases.json").toFile());
    }

    static ProviderHttpResponse reply(int status, String body, String retryAfter) {
        ProviderHttpHeaders headers =
                retryAfter == null
                        ? ProviderHttpHeaders.EMPTY
                        : new ProviderHttpHeaders(
                                Collections.singletonMap("Retry-After", Arrays.asList(retryAfter)));
        return ProviderHttpResponse.buffered(
                status, headers, body.getBytes(StandardCharsets.UTF_8));
    }

    private static JsonNode eventJson(TriggerEvent<CardChangedEvent> event) {
        return JSON.createObjectNode()
                .put("id", event.getId())
                .put(
                        "occurredAt",
                        Rfc3339NanoTimestamp.fromOffsetDateTime(event.getOccurredAt()).toWire())
                .set("payload", JSON.valueToTree(event.getPayload()));
    }

    private static String hash(String value) throws Exception {
        byte[] digest =
                MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8));
        StringBuilder hex = new StringBuilder();
        for (byte code : digest) hex.append(String.format(Locale.ROOT, "%02x", code & 255));
        return hex.toString();
    }

    private static List<JsonNode> bulk(JsonNode bulk) {
        List<JsonNode> actions = new ArrayList<>();
        for (long index = 0; index < bulk.required("count").asLong(); index++) {
            long milliseconds =
                    bulk.required("startUnixMilli").asLong()
                            + index * bulk.required("spacingMilli").asLong();
            String id =
                    String.format(
                            Locale.ROOT,
                            "%08x%016x",
                            milliseconds / 1000,
                            bulk.required("firstSequence").asLong() + index);
            ObjectNode action =
                    JSON.createObjectNode()
                            .put("id", id)
                            .put("type", "createCard")
                            .put(
                                    "date",
                                    CardActionCursor.format(Instant.ofEpochMilli(milliseconds)))
                            .put("idMemberCreator", "5a1e4c7b2f0d3e6a9b8c7d6e");
            action.putObject("data").putObject("card").put("id", "6512f0a1c2d3e4f5a6b73001");
            actions.add(action);
        }
        return actions;
    }

    private static final class Board implements ProviderHttpTransport {
        final List<ObjectNode> requests = new ArrayList<>();
        List<JsonNode> visible = Collections.emptyList();

        @Override
        public ProviderHttpResponse send(ProviderHttpRequest request) throws IOException {
            assertEquals("GET", request.getMethod());
            assertEquals(AUTHORIZATION, request.getHeaders().get("Authorization"));
            URI uri = URI.create(request.getUrl());
            ObjectNode query = JSON.createObjectNode().put("path", uri.getPath());
            for (String pair : uri.getRawQuery().split("&")) {
                String[] parts = pair.split("=", 2);
                query.put(
                        URLDecoder.decode(parts[0], "UTF-8"), URLDecoder.decode(parts[1], "UTF-8"));
            }
            requests.add(query);
            String before = query.path("before").asText();
            Set<String> types =
                    new HashSet<>(Arrays.asList(query.required("filter").asText().split(",")));
            Instant since = query.has("since") ? Instant.parse(query.get("since").asText()) : null;
            Comparator<JsonNode> ordering =
                    Comparator.comparing((JsonNode row) -> Instant.parse(row.get("date").asText()))
                            .thenComparing(row -> row.get("id").asText());
            List<JsonNode> page =
                    visible.stream()
                            .filter(row -> types.contains(row.get("type").asText()))
                            .filter(
                                    row ->
                                            since == null
                                                    || Instant.parse(row.get("date").asText())
                                                            .isAfter(since))
                            .filter(
                                    row ->
                                            before.isEmpty()
                                                    || row.get("id").asText().compareTo(before) < 0)
                            .sorted(ordering.reversed())
                            .limit(query.required("limit").asInt())
                            .collect(Collectors.toList());
            return reply(200, JSON.writeValueAsString(page), null);
        }
    }
}
