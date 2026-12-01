// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.io.IOException;
import java.time.DateTimeException;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

@JsonIgnoreProperties(ignoreUnknown = true)
final class TicketChangeCursor {
    static final int LAST_PAGE = 300;
    static final long OVERLAP_SECONDS = 60;
    private static final int MAX_DELIVERED = 1500;

    @JsonProperty String updatedSince;

    @JsonProperty
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    String windowStart;

    @JsonProperty
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    int page;

    @JsonProperty
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    String floor;

    @JsonProperty
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    List<String> delivered = new ArrayList<>();

    String encode() throws IOException {
        return FreshdeskClient.JSON.writeValueAsString(this);
    }

    static Position decode(String token) throws TicketChangeFetcher.InvalidCursor {
        try {
            TicketChangeCursor cursor =
                    FreshdeskClient.JSON.readValue(token, TicketChangeCursor.class);
            if (cursor == null) throw new IllegalArgumentException();
            Instant since = parse(cursor.updatedSince);
            Instant floor = blank(cursor.floor) ? null : parse(cursor.floor);
            Instant window = steadyStart(since, floor);
            int page = 1;
            if (cursor.page != 0 || !blank(cursor.windowStart)) {
                window = parse(cursor.windowStart);
                if (window.isAfter(since)
                        || cursor.page < 0
                        || cursor.page == 1
                        || cursor.page > LAST_PAGE) throw new IllegalArgumentException();
                if (cursor.page == 0) window = later(window, floor);
                else page = cursor.page;
            }
            if (cursor.delivered == null) cursor.delivered = new ArrayList<>();
            for (String key : cursor.delivered)
                if (key == null) throw new IllegalArgumentException();
            return new Position(cursor, since, floor, window, page);
        } catch (IOException | IllegalArgumentException | DateTimeException invalid) {
            throw new TicketChangeFetcher.InvalidCursor();
        }
    }

    void finish(Instant highWater, Instant window, Instant currentFloor) {
        updatedSince = seconds(highWater);
        Instant steady = steadyStart(highWater, currentFloor);
        Instant overflowFloor = trimDelivered(window.isBefore(steady) ? window : steady);
        Instant finalFloor = later(currentFloor, overflowFloor);
        floor =
                finalFloor != null && finalFloor.isAfter(highWater.minusSeconds(OVERLAP_SECONDS))
                        ? seconds(finalFloor)
                        : null;
    }

    private Instant trimDelivered(Instant window) {
        Set<String> seen = new HashSet<>();
        List<Version> versions = new ArrayList<>();
        for (String key : delivered) {
            int separator = key.indexOf('@');
            if (separator < 0 || !seen.add(key)) continue;
            try {
                long second = Long.parseLong(key.substring(separator + 1));
                if (second >= window.getEpochSecond() && second < Instant.MAX.getEpochSecond())
                    versions.add(new Version(second, key));
            } catch (NumberFormatException invalid) {
                // A malformed version cannot identify a delivered ticket.
            }
        }
        versions.sort(Comparator.comparingLong(version -> version.second));
        int index = Math.max(0, versions.size() - MAX_DELIVERED);
        Instant floor = null;
        if (index > 0) {
            long earliest = versions.get(index).second;
            if (versions.get(index - 1).second == earliest) {
                earliest = Math.addExact(earliest, 1);
                while (index < versions.size() && versions.get(index).second < earliest) index++;
            }
            floor = Instant.ofEpochSecond(earliest);
        }
        delivered.clear();
        for (; index < versions.size(); index++) delivered.add(versions.get(index).key);
        return floor;
    }

    static Instant steadyStart(Instant highWater, Instant floor) {
        return later(highWater.minusSeconds(OVERLAP_SECONDS), floor);
    }

    static Instant later(Instant left, Instant right) {
        if (right == null) return left;
        return left == null || left.isBefore(right) ? right : left;
    }

    static String seconds(Instant time) {
        return time.truncatedTo(ChronoUnit.SECONDS).toString();
    }

    private static Instant parse(String value) {
        if (blank(value)) throw new IllegalArgumentException();
        Instant time = TicketRecords.parseTime(value);
        if (!seconds(time).equals(value)) throw new IllegalArgumentException();
        return time;
    }

    private static boolean blank(String value) {
        return value == null || value.isEmpty();
    }

    static final class Position {
        final TicketChangeCursor cursor;
        final Instant since;
        final Instant floor;
        final Instant window;
        final int page;

        Position(
                TicketChangeCursor cursor, Instant since, Instant floor, Instant window, int page) {
            this.cursor = cursor;
            this.since = since;
            this.floor = floor;
            this.window = window;
            this.page = page;
        }
    }

    private static final class Version {
        final long second;
        final String key;

        Version(long second, String key) {
            this.second = second;
            this.key = key;
        }
    }
}
