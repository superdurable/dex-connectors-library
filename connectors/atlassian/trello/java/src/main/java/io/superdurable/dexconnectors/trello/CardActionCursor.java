// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import static io.superdurable.dexconnectors.trello.CardRecords.*;
import static io.superdurable.dexconnectors.trello.TrelloClient.JSON;

import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

import java.io.IOException;
import java.time.Instant;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeFormatterBuilder;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeSet;

final class CardActionCursor {
    static final long LOOKBACK_SECONDS = 60;
    private static final int MAX_SEEN_IDS = 2000;
    private static final DateTimeFormatter MILLISECONDS =
            new DateTimeFormatterBuilder().appendInstant(3).toFormatter();

    final String boardId;
    final String watermark;
    final List<String> seen;
    final String floor;

    CardActionCursor(String boardId, String watermark, List<String> seen, String floor) {
        this.boardId = boardId;
        this.watermark = watermark;
        this.seen = seen;
        this.floor = floor;
    }

    static CardActionCursor empty(String boardId) {
        return new CardActionCursor(boardId, "", Collections.emptyList(), "");
    }

    static CardActionCursor decode(String token, String expectedBoard) throws IOException {
        // The Go decoder reads one object and permits trailing text.
        JsonNode wire;
        try (JsonParser parser = JSON.getFactory().createParser(token)) {
            wire =
                    JSON.reader()
                            .without(
                                    com.fasterxml.jackson.databind.DeserializationFeature
                                            .FAIL_ON_TRAILING_TOKENS)
                            .readTree(parser);
        }
        requireObject(wire);
        String board = "";
        String watermark = "";
        String floor = "";
        List<String> ids = new ArrayList<>();
        Iterator<Map.Entry<String, JsonNode>> fields = wire.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey().toLowerCase(Locale.ROOT)) {
                case "boardid":
                    if (!value.isNull()) board = text(value);
                    break;
                case "watermark":
                    if (!value.isNull()) watermark = text(value);
                    break;
                case "seenactionids":
                    ids.clear();
                    if (!value.isNull() && !value.isArray())
                        throw new IllegalArgumentException("Invalid Trello action IDs");
                    for (JsonNode id : value) ids.add(text(id));
                    break;
                case "flooractionid":
                    if (!value.isNull()) floor = text(value);
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Trello cursor field");
            }
        }
        if (!expectedBoard.equals(board))
            throw new IllegalArgumentException("Trello cursor belongs to another board");
        if (!watermark.isEmpty()) instant(Rfc3339NanoTimestamp.fromWire(watermark));
        validateCursorId(floor);
        ids.forEach(CardActionCursor::validateCursorId);
        return new CardActionCursor(board, watermark, ids, floor);
    }

    String encode() {
        ObjectNode cursor = JSON.createObjectNode().put("boardId", boardId);
        if (!watermark.isEmpty()) cursor.put("watermark", watermark);
        if (!seen.isEmpty()) {
            ArrayNode ids = cursor.putArray("seenActionIds");
            seen.forEach(ids::add);
        }
        if (!floor.isEmpty()) cursor.put("floorActionId", floor);
        return cursor.toString();
    }

    Instant watermarkTime() {
        return watermark.isEmpty() ? null : instant(Rfc3339NanoTimestamp.fromWire(watermark));
    }

    CardActionCursor advance(Collection<String> added, Instant latest, boolean emitted) {
        Instant horizon = latest == null ? null : latest.minusSeconds(LOOKBACK_SECONDS + 1);
        TreeSet<String> retained = new TreeSet<>(seen);
        retained.addAll(added);
        retained.removeIf(id -> !isInside(id, horizon));
        String nextFloor = floor;
        while (retained.size() > MAX_SEEN_IDS) {
            String dropped = retained.pollFirst();
            if (dropped.compareTo(nextFloor) > 0) nextFloor = dropped;
        }
        if (!isInside(nextFloor, horizon)) nextFloor = "";
        return new CardActionCursor(
                boardId,
                emitted && latest != null ? format(latest) : watermark,
                new ArrayList<>(retained),
                nextFloor);
    }

    static String format(Instant time) {
        return MILLISECONDS.format(time);
    }

    private static boolean isInside(String id, Instant horizon) {
        if (!validId(id)) return false;
        Instant created = Instant.ofEpochSecond(Long.parseLong(id.substring(0, 8), 16));
        return horizon == null || !created.isBefore(horizon);
    }

    private static void validateCursorId(String id) {
        if (!id.isEmpty() && (!validId(id) || !id.equals(id.toLowerCase(Locale.ROOT))))
            throw new IllegalArgumentException("Invalid Trello cursor action ID");
    }
}
