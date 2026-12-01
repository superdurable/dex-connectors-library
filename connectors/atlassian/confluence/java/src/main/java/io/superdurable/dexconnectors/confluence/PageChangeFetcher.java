// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import static io.superdurable.dexconnectors.confluence.ConfluencePages.encodeQuery;
import static io.superdurable.dexconnectors.confluence.ConfluencePages.text;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.pollingtrigger.TriggerCredentialCalls;
import io.superdurable.dexconnectors.sdk.projectconfig.KeyedSnapshot;
import io.superdurable.dexconnectors.sdk.projectconfig.KeyedSnapshotEntry;
import io.superdurable.dexconnectors.sdk.projectconfig.PollCursorState;
import io.superdurable.dexconnectors.sdk.trigger.TriggerContext;
import io.superdurable.dexconnectors.sdk.trigger.TriggerEvent;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.DateTimeException;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;

final class PageChangeFetcher {
    private static final Duration LOOKBACK = Duration.ofMinutes(10);
    private static final DateTimeFormatter CQL_TIME = DateTimeFormatter.ofPattern("uuuu-MM-dd HH:mm", Locale.ROOT)
            .withZone(ZoneOffset.UTC);
    private static final int MAXIMUM_SEED_PAGES = 100;
    private static final int MAXIMUM_RESULTS = 500;
    private static final int MAXIMUM_TRACKED_PAGES = 10_000;
    private final ConfluenceClient client;
    private final Call call;
    private final String spaceKey;
    private final Clock clock;

    PageChangeFetcher(ConfluenceClient client, ConnectionRef connection, PageChangedTriggerConfiguration configuration) {
        this(client, connection, configuration, Clock.systemUTC());
    }

    PageChangeFetcher(ConfluenceClient client, ConnectionRef connection, PageChangedTriggerConfiguration configuration,
            Clock clock) {
        this.client = client;
        this.call = TriggerCredentialCalls.newTriggerCredentialCall(connection,
                GeneratedTriggerBindings.pageChangedTriggerDefinition().getTrigger());
        this.spaceKey = configuration.spaceKey;
        this.clock = clock;
    }

    Page fetch(TriggerContext context, PollCursorState state) throws IOException, InterruptedException {
        ObjectNode position = state == null ? null : position(state.getToken());
        if (position != null && !spaceKey.equals(text(position.path("spaceKey"))))
            throw new InvalidCursor();
        if (client.needsSiteLookup()) client.pollQuota.await(context);
        ConfluenceClient.Session session;
        try {
            session = client.openSession(call);
        } catch (ConfluenceClient.ReadFailure unavailable) {
            throw providerFailure(unavailable);
        }
        return state == null ? seed(context, session) : fetchNext(context, session, state, position);
    }

    private Page seed(TriggerContext context, ConfluenceClient.Session session)
            throws IOException, InterruptedException {
        Instant started = clock.instant();
        Instant window = started.minus(LOOKBACK);
        String cql = cql(spaceKey, window);
        String cursor = "";
        SeenPages snapshot = new SeenPages(null);
        for (int page = 0; page < MAXIMUM_SEED_PAGES; page++) {
            SearchPagesOutput result = search(context, session, cql, cursor);
            for (PageSummary summary : result.pages) {
                if (!modifiedAt(summary).isBefore(window) && !snapshot.hasVersion(summary)) snapshot.track(summary);
            }
            if (result.nextCursor.isEmpty() || reachesLookback(result, window)) {
                ObjectNode token = ConfluenceClient.JSON.createObjectNode()
                        .put("cloudId", session.cloudId()).put("scannedThrough", timestamp(started));
                if (!spaceKey.isEmpty()) token.put("spaceKey", spaceKey);
                return new Page(token, snapshot.build(), Collections.emptyList());
            }
            cursor = result.nextCursor;
        }
        throw new IOException("Confluence pageChanged baseline exceeded 100 search pages");
    }

    private Page fetchNext(TriggerContext context, ConfluenceClient.Session session, PollCursorState state,
            ObjectNode position) throws IOException, InterruptedException {
        if (!session.cloudId().equals(text(position.path("cloudId")))) throw new InvalidCursor();
        Instant window = cursorTime(position.path("scannedThrough")).minus(LOOKBACK);
        String expectedCql = cql(spaceKey, window);
        ObjectNode scan = scan(position, expectedCql);
        SeenPages seen = new SeenPages(state.getSnapshot());
        SearchPagesOutput result;
        try {
            result = search(context, session, expectedCql, text(scan.path("searchCursor")));
        } catch (RejectedSearchCursor expired) {
            scan.remove("searchCursor");
            return new Page(position, seen.build(), Collections.emptyList());
        }
        List<TriggerEvent<PageChangedEvent>> events = new ArrayList<>();
        for (PageSummary summary : result.pages) {
            if (modifiedAt(summary).isBefore(window) || seen.hasVersion(summary)) continue;
            events.add(event(session.cloudId(), summary));
            seen.track(summary);
        }
        Collections.reverse(events);
        if (result.nextCursor.isEmpty() || reachesLookback(result, window)) {
            Instant started = cursorTime(scan.path("startedAt"));
            position.put("scannedThrough", timestamp(started));
            position.remove("scan");
            seen.prune(started.minus(LOOKBACK));
        } else {
            scan.put("searchCursor", result.nextCursor);
        }
        return new Page(position, seen.build(), events);
    }

    private ObjectNode scan(ObjectNode position, String expectedCql) throws InvalidCursor {
        JsonNode saved = position.path("scan");
        if (saved.isMissingNode() || saved.isNull())
            return position.putObject("scan").put("startedAt", timestamp(clock.instant())).put("cql", expectedCql);
        if (!saved.isObject()) throw new InvalidCursor();
        cursorTime(saved.path("startedAt"));
        try {
            String cursor = text(saved.path("searchCursor"));
            if (!expectedCql.equals(text(saved.path("cql"))) || (!cursor.isEmpty() && !ConfluencePages.isCursor(cursor)))
                throw new InvalidCursor();
        } catch (IllegalArgumentException invalid) {
            throw new InvalidCursor();
        }
        return (ObjectNode) saved;
    }

    private SearchPagesOutput search(TriggerContext context, ConfluenceClient.Session session, String cql,
            String cursor) throws IOException, InterruptedException {
        client.pollQuota.await(context);
        String path = "/wiki/rest/api/content/search?cql=" + encodeQuery(cql) + "&limit=100&expand=space%2Cversion";
        if (!cursor.isEmpty()) path += "&cursor=" + encodeQuery(cursor);
        try {
            ConfluenceClient.Exchange response = session.get(path);
            if (response.status == 400 && !cursor.isEmpty()) throw new RejectedSearchCursor();
            if (response.status == 503 && !response.retryAfter.isZero()) throw new RateLimited(response.retryAfter);
            JsonNode document = response.readDocument();
            if (document.path("results").size() > MAXIMUM_RESULTS)
                throw new IOException("Confluence pageChanged search exceeded the result bound");
            SearchPagesOutput result = ConfluencePages.searchResults(document, cql, null);
            for (PageSummary page : result.pages) {
                if (page.versionNumber < 1 || page.lastModifiedAt.isZero())
                    throw new IOException("Confluence pageChanged result lacks a version or modification time");
                modifiedAt(page);
            }
            return result;
        } catch (ConfluenceClient.ReadFailure failure) {
            throw providerFailure(failure);
        } catch (IllegalArgumentException | DateTimeException invalid) {
            throw new IOException("Confluence returned an invalid pageChanged search response", invalid);
        }
    }

    private static IOException providerFailure(ConfluenceClient.ReadFailure failure) {
        return failure.kind == FailureKind.RATE_LIMIT
                ? new RateLimited(failure.delay) : new IOException(failure.getMessage(), failure);
    }

    static String cql(String spaceKey, Instant window) {
        String space = spaceKey.isEmpty() ? "" : " AND space = " + PageSearchFilter.quoteCqlString(spaceKey);
        return "type = page" + space + " AND lastmodified >= \""
                + CQL_TIME.format(window.minus(Duration.ofHours(12))) + "\" ORDER BY lastmodified DESC";
    }

    private static ObjectNode position(String token) throws InvalidCursor {
        try {
            JsonNode node = ConfluenceClient.JSON.readTree(token);
            if (node == null || !node.isObject() || text(node.path("cloudId")).isEmpty()) throw new InvalidCursor();
            cursorTime(node.path("scannedThrough"));
            text(node.path("spaceKey"));
            return (ObjectNode) node;
        } catch (IOException | IllegalArgumentException invalid) {
            throw new InvalidCursor();
        }
    }

    private static Instant cursorTime(JsonNode wire) throws InvalidCursor {
        try {
            Rfc3339NanoTimestamp timestamp = Rfc3339NanoTimestamp.fromWire(text(wire));
            if (timestamp.isZero()) throw new InvalidCursor();
            return timestamp.toOffsetDateTime().toInstant();
        } catch (IllegalArgumentException | DateTimeException invalid) {
            throw new InvalidCursor();
        }
    }

    private static boolean reachesLookback(SearchPagesOutput result, Instant window) {
        return result.pages.stream().anyMatch(page -> modifiedAt(page).isBefore(window));
    }

    static TriggerEvent<PageChangedEvent> event(String cloud, PageSummary page) {
        String id = "confluence-page-" + digest(cloud + "\0" + page.id + "\0" + page.versionNumber, 16);
        return new TriggerEvent<>(id, page.lastModifiedAt.toOffsetDateTime().withOffsetSameInstant(ZoneOffset.UTC),
                new PageChangedEvent(cloud, page.versionNumber == 1 ? "created" : "updated", page));
    }

    private static Instant modifiedAt(PageSummary page) {
        return page.lastModifiedAt.toOffsetDateTime().toInstant();
    }

    private static String timestamp(Instant instant) {
        return Rfc3339NanoTimestamp.fromInstant(instant).toString();
    }

    private static String digest(String input, int bytes) {
        try {
            byte[] hash = MessageDigest.getInstance("SHA-256").digest(input.getBytes(StandardCharsets.UTF_8));
            StringBuilder text = new StringBuilder(bytes * 2);
            for (int index = 0; index < bytes; index++) {
                text.append(Character.forDigit((hash[index] >>> 4) & 15, 16));
                text.append(Character.forDigit(hash[index] & 15, 16));
            }
            return text.toString();
        } catch (NoSuchAlgorithmException unavailable) {
            throw new AssertionError(unavailable);
        }
    }

    static final class Page {
        final String token;
        final KeyedSnapshot snapshot;
        final List<TriggerEvent<PageChangedEvent>> events;
        final boolean hasMore;

        Page(ObjectNode position, KeyedSnapshot snapshot, List<TriggerEvent<PageChangedEvent>> events) {
            this.token = position.toString();
            this.snapshot = snapshot;
            this.events = events;
            this.hasMore = position.hasNonNull("scan");
        }
    }

    private static final class SeenPages {
        private final Map<String, KeyedSnapshotEntry> entries = new TreeMap<>();

        SeenPages(KeyedSnapshot previous) {
            if (previous != null) {
                for (KeyedSnapshotEntry entry : previous.getEntries()) entries.put(entry.getKey(), entry);
            }
        }

        boolean hasVersion(PageSummary page) {
            JsonNode version = readValue(entries.get(page.id)).path("versionNumber");
            return version.isIntegralNumber() && version.canConvertToLong() && version.longValue() >= page.versionNumber;
        }

        void track(PageSummary page) {
            byte[] value = ConfluenceClient.JSON.createObjectNode().put("versionNumber", page.versionNumber)
                    .put("lastModifiedAt", timestamp(modifiedAt(page))).toString().getBytes(StandardCharsets.UTF_8);
            entries.put(page.id, new KeyedSnapshotEntry(page.id, digest(page.id + "\0" + page.versionNumber, 8), 0, value));
        }

        void prune(Instant window) {
            entries.values().removeIf(entry -> {
                try {
                    return cursorTime(readValue(entry).path("lastModifiedAt")).isBefore(window);
                } catch (InvalidCursor invalid) {
                    return true;
                }
            });
        }

        KeyedSnapshot build() {
            List<KeyedSnapshotEntry> ranked = new ArrayList<>(entries.values());
            if (ranked.size() > MAXIMUM_TRACKED_PAGES) {
                ranked.sort(Comparator.<KeyedSnapshotEntry>comparingLong(
                        entry -> entry.getSeen() == 0 ? Long.MAX_VALUE : entry.getSeen())
                        .reversed().thenComparing(KeyedSnapshotEntry::getKey));
                ranked = new ArrayList<>(ranked.subList(0, MAXIMUM_TRACKED_PAGES));
                ranked.sort(Comparator.comparing(KeyedSnapshotEntry::getKey));
            }
            return new KeyedSnapshot(ranked);
        }

        private static JsonNode readValue(KeyedSnapshotEntry entry) {
            if (entry != null) {
                byte[] value = entry.getValue();
                if (value != null) {
                    try {
                        JsonNode parsed = ConfluenceClient.JSON.readTree(value);
                        if (parsed != null) return parsed;
                    } catch (IOException invalid) {
                        // An unreadable entry must not hide an event from the next poll.
                    }
                }
            }
            return com.fasterxml.jackson.databind.node.MissingNode.getInstance();
        }
    }

    static final class InvalidCursor extends IOException {
        InvalidCursor() {
            super("Confluence pageChanged cursor is invalid for this binding");
        }
    }

    private static final class RejectedSearchCursor extends IOException {}

    static final class RateLimited extends IOException {
        final Duration retryAfter;

        RateLimited(Duration retryAfter) {
            super("Confluence rate limited its page search");
            this.retryAfter = retryAfter;
        }
    }
}
