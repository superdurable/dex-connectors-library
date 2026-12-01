// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.pollingtrigger.TriggerCredentialCalls;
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
import java.time.ZonedDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

final class IssueChangeFetcher {
    private static final long MINUTE_MS = 60_000;
    private static final int MAXIMUM_SEED_PAGES = 10;
    private static final int MAXIMUM_CHANGES_PER_PAGE = 500;
    private final JiraClient client;
    private final Call call;
    private final String projectClause;
    private final String projectIdentity;
    private final Clock clock;
    private long jiraClockOffsetMs;

    IssueChangeFetcher(JiraClient client, ConnectionRef connection, IssueChangedTriggerConfiguration configuration) {
        this(client, connection, configuration, Clock.systemUTC());
    }

    IssueChangeFetcher(JiraClient client, ConnectionRef connection, IssueChangedTriggerConfiguration configuration, Clock clock) {
        this.client = client;
        this.call = TriggerCredentialCalls.newTriggerCredentialCall(connection,
                GeneratedTriggerBindings.issueChangedTriggerDefinition().getTrigger());
        this.projectClause = configuration.clause();
        this.projectIdentity = configuration.identity();
        this.clock = clock;
    }

    Page fetch(TriggerContext context, PollCursorState state) throws IOException, InterruptedException {
        IssueChangeCursor position = state == null ? null : IssueChangeCursor.decode(state.getToken());
        if (position != null && !projectIdentity.equals(position.project)) throw new InvalidCursor();
        if (client.needsSiteLookup()) client.pollQuota.await(context);
        JiraClient.Session session;
        try {
            session = client.openPollSession(call);
        } catch (JiraClient.ReadFailure failure) {
            throw providerFailure(failure);
        }
        if (position == null) return seed(context, session);
        if (!position.cloudId.equals(session.cloudId())) throw new InvalidCursor();
        return fetchNext(context, session, position);
    }

    private Page seed(TriggerContext context, JiraClient.Session session) throws IOException, InterruptedException {
        String jql = projectClause + "updated >= -4m ORDER BY updated DESC";
        List<IssueChangeCursor.IssueVersion> versions = new ArrayList<>();
        String token = "";
        for (int index = 0; index < MAXIMUM_SEED_PAGES; index++) {
            SearchPage page = search(context, session, jql, Collections.singletonList("updated"), token);
            if (page == null) throw new IOException("Jira rejected the baseline page token");
            for (JsonNode resource : page.issues) {
                versions.add(baselineVersion(resource));
            }
            if (page.token.isEmpty() || page.token.equals(token)) break;
            token = page.token;
        }
        IssueChangeCursor position = new IssueChangeCursor();
        position.cloudId = session.cloudId();
        position.project = projectIdentity;
        position.updatedThrough = jiraNow();
        for (IssueChangeCursor.IssueVersion version : versions)
            position.updatedThrough = Math.max(position.updatedThrough, version.updated);
        position.seenVersions = IssueChangeCursor.recentVersions(Collections.emptyList(), versions, position.updatedThrough);
        return new Page(position, Collections.emptyList(), false);
    }

    private Page fetchNext(TriggerContext context, JiraClient.Session session, IssueChangeCursor position)
            throws IOException, InterruptedException {
        long now = jiraNow();
        long lookback = IssueChangeCursor.LOOKBACK_MS;
        if (!position.pageToken.isEmpty() && now - position.searchStartedAt > lookback) position.pageToken = "";
        SearchPage page = searchChanges(context, session, position, now);
        if (page == null) {
            position.pageToken = "";
            page = searchChanges(context, session, position, now);
            if (page == null) throw new IOException("Jira rejected the issue search without a page token");
        }
        if (page.issues.size() > MAXIMUM_CHANGES_PER_PAGE)
            throw new IOException("Jira issue search exceeded the change page bound");
        Set<String> seen = new HashSet<>(position.seenVersions);
        long threshold = position.updatedThrough - lookback;
        List<IssueChangeCursor.IssueVersion> delivered = new ArrayList<>();
        List<TriggerEvent<IssueChangedEvent>> events = new ArrayList<>();
        long updatedThrough = position.updatedThrough;
        for (JsonNode resource : page.issues) {
            Issue issue;
            try {
                issue = JiraIssueWire.read(resource, Collections.emptyList(), false);
            } catch (IllegalArgumentException invalid) {
                throw new IOException("Jira returned an invalid issue in the change page", invalid);
            }
            long updated = millis(issue.updatedAt);
            IssueChangeCursor.IssueVersion version = new IssueChangeCursor.IssueVersion(issue.id, updated);
            if (updated < threshold || !seen.add(version.key())) continue;
            updatedThrough = Math.max(updatedThrough, updated);
            delivered.add(version);
            events.add(event(session.cloudId(), issue));
        }
        IssueChangeCursor next = new IssueChangeCursor();
        next.cloudId = position.cloudId;
        next.project = position.project;
        next.updatedThrough = updatedThrough;
        next.seenVersions = IssueChangeCursor.recentVersions(position.seenVersions, delivered, updatedThrough);
        boolean more = !page.token.isEmpty() && !page.token.equals(position.pageToken);
        if (more && updatedThrough - position.searchFloor < lookback + MINUTE_MS) {
            next.pageToken = page.token;
            next.searchMinutes = position.searchMinutes;
            next.searchStartedAt = position.searchStartedAt;
            next.searchFloor = position.searchFloor;
        }
        return new Page(next, events, more);
    }

    private SearchPage searchChanges(TriggerContext context, JiraClient.Session session, IssueChangeCursor position, long now)
            throws IOException, InterruptedException {
        if (position.pageToken.isEmpty()) {
            position.searchFloor = position.updatedThrough - IssueChangeCursor.LOOKBACK_MS;
            long elapsed = Math.min(Math.max(now - position.searchFloor, 0), Long.MAX_VALUE / 1_000_000);
            position.searchMinutes = elapsed / MINUTE_MS + 2;
            position.searchStartedAt = now;
        }
        String jql = projectClause + "updated >= -" + position.searchMinutes + "m ORDER BY updated ASC";
        return search(context, session, jql, JiraIssueWire.STANDARD_FIELDS, position.pageToken);
    }

    private SearchPage search(TriggerContext context, JiraClient.Session session, String jql, List<String> fields, String token)
            throws IOException, InterruptedException {
        client.pollQuota.await(context);
        ObjectNode body = JiraClient.JSON.createObjectNode().put("jql", jql).put("maxResults", 100);
        body.set("fields", JiraClient.JSON.valueToTree(fields));
        if (!token.isEmpty()) body.put("nextPageToken", token);
        JiraClient.Exchange response = session.read("POST", "/search/jql", body.toString().getBytes(StandardCharsets.UTF_8));
        if (response.providerDate != null) {
            try {
                Instant date = ZonedDateTime.parse(response.providerDate, DateTimeFormatter.RFC_1123_DATE_TIME).toInstant();
                jiraClockOffsetMs = date.toEpochMilli() - clock.millis();
            } catch (DateTimeException invalid) {
                // Keep the last known provider clock offset.
            }
        }
        if (response.status == 400 && !token.isEmpty()) return null;
        if (response.status == 429 || response.status == 503 && response.hasRetryAfter)
            throw new RateLimited(response.retryAfter);
        try {
            JsonNode document = JiraIssueWire.object(response.readDocument());
            String next = JiraIssueWire.text(document.path("nextPageToken"));
            if (next.length() > 4096 || !next.chars().allMatch(character -> character >= 0x21 && character <= 0x7e))
                throw new IllegalArgumentException("Invalid Jira page token");
            return new SearchPage(JiraIssueWire.array(document.path("issues")), next);
        } catch (JiraClient.ReadFailure failure) {
            throw providerFailure(failure);
        } catch (IllegalArgumentException invalid) {
            throw new IOException("Jira returned an invalid issue search page", invalid);
        }
    }

    private static IssueChangeCursor.IssueVersion baselineVersion(JsonNode resource) throws IOException {
        try {
            String id = JiraIssueWire.text(resource.path("id"));
            Rfc3339NanoTimestamp time = JiraIssueWire.timestamp(JiraIssueWire.text(resource.path("fields").path("updated")));
            if (!JiraIssueWire.NUMERIC_ID.matcher(id).matches() || time.isZero())
                throw new IllegalArgumentException("Invalid Jira issue version");
            return new IssueChangeCursor.IssueVersion(id, millis(time));
        } catch (IllegalArgumentException invalid) {
            throw new IOException("Jira baseline issue lacks a valid ID or update time", invalid);
        }
    }

    private static IOException providerFailure(JiraClient.ReadFailure failure) {
        return failure.kind == FailureKind.RATE_LIMIT ? new RateLimited(failure.delay)
                : new IOException(failure.getMessage(), failure);
    }

    private long jiraNow() {
        return clock.millis() + jiraClockOffsetMs;
    }

    static TriggerEvent<IssueChangedEvent> event(String cloud, Issue issue) {
        String version = cloud + "\0" + issue.id + "\0" + millis(issue.updatedAt);
        String id;
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(version.getBytes(StandardCharsets.UTF_8));
            StringBuilder text = new StringBuilder("jira-");
            for (int index = 0; index < 16; index++) {
                text.append(Character.forDigit(digest[index] >>> 4 & 15, 16));
                text.append(Character.forDigit(digest[index] & 15, 16));
            }
            id = text.toString();
        } catch (NoSuchAlgorithmException missing) {
            throw new IllegalStateException("SHA-256 is unavailable", missing);
        }
        boolean wasCreated = !issue.createdAt.isZero()
                && Duration.between(issue.createdAt.toOffsetDateTime(), issue.updatedAt.toOffsetDateTime())
                        .abs().compareTo(Duration.ofSeconds(1)) <= 0;
        return new TriggerEvent<>(id, issue.updatedAt.toOffsetDateTime(), new IssueChangedEvent(cloud, wasCreated ? "created" : "updated", issue));
    }

    private static long millis(Rfc3339NanoTimestamp time) {
        return time.toOffsetDateTime().toInstant().toEpochMilli();
    }

    static final class Page {
        final String token;
        final List<TriggerEvent<IssueChangedEvent>> events;
        final boolean hasMore;

        Page(IssueChangeCursor position, List<TriggerEvent<IssueChangedEvent>> events, boolean hasMore) {
            this.token = position.encode();
            this.events = events;
            this.hasMore = hasMore;
        }
    }

    private static final class SearchPage {
        final JsonNode issues;
        final String token;

        SearchPage(JsonNode issues, String token) {
            this.issues = issues;
            this.token = token;
        }
    }

    static final class InvalidCursor extends IOException {
        InvalidCursor() { super("Jira issueChanged cursor is invalid for this binding"); }
    }

    static final class RateLimited extends IOException {
        final Duration retryAfter;

        RateLimited(Duration retryAfter) {
            super("Jira rate limited its issue search");
            this.retryAfter = retryAfter;
        }
    }
}
