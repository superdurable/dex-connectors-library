// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.projectconfig.PollCursorState;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import io.superdurable.dexconnectors.sdk.trigger.TriggerContext;
import io.superdurable.dexconnectors.sdk.trigger.TriggerEvent;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Paths;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.stream.Collectors;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class IssueChangeFetcherTest {
    private static final String CLOUD = "1324a887-45db-1bf4-1e99-ef0ff456d421";
    private static final long START = 1_793_610_000_000L;
    private static final ConnectionRef CONNECTION = new ConnectionRef("atlassian", "jira");

    @Test void matchesGoCursorAndEventRecordings() throws Exception {
        JsonNode cases = cases();
        for (JsonNode fixture : cases.required("decode")) {
            String token = fixture.required("token").asText();
            if (!fixture.required("isValid").asBoolean()) {
                assertThrows(IssueChangeFetcher.InvalidCursor.class, () -> IssueChangeCursor.decode(token), token);
            } else {
                IssueChangeCursor position = IssueChangeCursor.decode(token);
                assertEquals(fixture.required("position"), JiraClient.JSON.readTree(position.encode()), token);
            }
        }
        for (JsonNode fixture : cases.required("encode")) {
            assertEquals(fixture.required("token").asText(),
                    IssueChangeCursor.decode(fixture.required("position").toString()).encode());
        }
        for (JsonNode fixture : cases.required("seenVersions")) {
            List<String> previous = new ArrayList<>();
            fixture.required("previous").forEach(value -> previous.add(value.asText()));
            List<IssueChangeCursor.IssueVersion> delivered = new ArrayList<>();
            fixture.required("versions").forEach(value ->
                    delivered.add(new IssueChangeCursor.IssueVersion(value.get(0).asText(), value.get(1).asLong())));
            assertEquals(fixture.required("kept"), JiraClient.JSON.valueToTree(IssueChangeCursor.recentVersions(
                    previous, delivered, fixture.required("updatedThrough").asLong())));
        }
        for (JsonNode fixture : cases.required("events")) {
            Issue issue = JiraIssueWire.read(fixture.required("resource"), Collections.emptyList(), false);
            TriggerEvent<IssueChangedEvent> event = IssueChangeFetcher.event(CLOUD, issue);
            assertEquals(fixture.required("eventId").asText(), event.getId());
            assertEquals(fixture.required("occurredAt").asText(),
                    Rfc3339NanoTimestamp.fromOffsetDateTime(event.getOccurredAt()).toWire());
            assertEquals(JiraClient.JSON.readTree(fixture.required("payload").asText()),
                    JiraClient.JSON.valueToTree(event.getPayload()));
        }
    }

    @Test void matchesGoBaselineAndChanges() throws Exception {
        JsonNode edited = issue(1, "OPS", START, START + 602_000);
        JsonNode created = issue(2, "OPS", START + 601_000, START + 601_000);
        JsonNode revised = issue(2, "OPS", START + 601_000, START + 633_000);
        Scenario scenario = new Scenario("seedAndFetch",
                Arrays.asList(page(""), page("", created, edited), page("", created, edited), page("", edited, revised)),
                operations(), 0);
        scenario.poll(START + 600_000, START + 603_000, START + 633_000, START + 633_000);
        scenario.verify();
    }

    @Test void matchesGoRejectedAndExpiredPageTokens() throws Exception {
        pages("rejectedPageToken", 150, 150, true);
        pages("staleSequence", 120, 121_120, false);
    }

    @Test void matchesGoMovedPageFloorAndProviderClock() throws Exception {
        List<JsonNode> issues = IntStream.rangeClosed(1, 150).mapToObj(index ->
                issue(index, "OPS", START + index * 12_000, START + index * 12_000)).collect(Collectors.toList());
        List<JsonNode> tail = new ArrayList<>(issues.subList(89, 149));
        tail.add(issue(11, "OPS", START + 132_000, START + 1_800_000));
        tail.add(issues.get(149));
        Scenario backlog = new Scenario("backlogShift", Arrays.asList(page(""),
                page("discarded-offset", issues.subList(0, 100)), page("", tail)), operations(), 0);
        backlog.poll(START, START + 1_800_000, START + 1_800_000);
        backlog.verify();

        JsonNode hr = issue(2, "HR", START + 1000, START + 1000);
        Scenario skewed = new Scenario("skewedClock", Arrays.asList(page(""),
                page("", issue(1, "OPS", START + 1000, START + 1000), hr), page("", hr)),
                new IssueChangedTriggerConfiguration("", "", ""), 600_000);
        skewed.poll(START, START + 1000);
        IssueChangeFetcher hrFetcher = skewed.fetcher(new IssueChangedTriggerConfiguration("", "HR", ""));
        assertThrows(IssueChangeFetcher.InvalidCursor.class, () -> hrFetcher.fetch(new TriggerContext(), skewed.position));
        IssueChangeFetcher.Page baseline = hrFetcher.fetch(new TriggerContext(), null);
        assertTrue(baseline.events.isEmpty());
        skewed.tokens.add(baseline.token);
        skewed.verify();
    }

    private static void pages(String name, int count, long restartMs, boolean rejects) throws Exception {
        JsonNode expected = cases().required("scenarios").required(name);
        String firstToken = IssueChangeCursor.decode(expected.required("tokens").get(1).asText()).pageToken;
        JsonNode requests = expected.required("requests");
        String finalToken = requests.get(requests.size() - 1).required("nextPageToken").asText();
        List<JsonNode> issues = IntStream.rangeClosed(1, count)
                .mapToObj(index -> issue(index, "OPS", START + index, START + index)).collect(Collectors.toList());
        List<JsonNode> replies = new ArrayList<>();
        replies.add(page(""));
        replies.add(page(firstToken, issues.subList(0, 100)));
        if (rejects) replies.add(JiraClient.JSON.createObjectNode());
        replies.add(page(finalToken, issues.subList(0, 100)));
        replies.add(page("", issues.subList(100, count)));
        Scenario scenario = new Scenario(name, replies, operations(), 0);
        scenario.poll(START, START + count, START + restartMs, START + restartMs);
        scenario.verify();
    }

    private static JsonNode cases() throws IOException {
        return JiraClient.JSON.readTree(Paths.get("../python/tests/fixtures/go-issue-change-cases.json").toFile());
    }

    private static IssueChangedTriggerConfiguration operations() {
        return new IssueChangedTriggerConfiguration("10000", "", "");
    }

    private static JsonNode issue(int index, String project, long created, long updated) {
        ObjectNode issue = JiraClient.JSON.createObjectNode().put("id", Integer.toString(20000 + index))
                .put("key", project + "-" + index);
        ObjectNode fields = issue.putObject("fields").put("summary", "Fixture")
                .put("created", Instant.ofEpochMilli(created).toString()).put("updated", Instant.ofEpochMilli(updated).toString());
        fields.putObject("status").put("id", "1").put("name", "To Do").putObject("statusCategory").put("key", "new");
        fields.putObject("project").put("id", "10000").put("key", project).put("name", project);
        fields.putObject("issuetype").put("id", "10001").put("name", "Task");
        return issue;
    }

    private static JsonNode page(String token, JsonNode... issues) {
        return page(token, Arrays.asList(issues));
    }

    private static JsonNode page(String token, List<JsonNode> issues) {
        ObjectNode result = JiraClient.JSON.createObjectNode().put("nextPageToken", token);
        result.set("issues", JiraClient.JSON.valueToTree(issues));
        return result;
    }

    private static final class Scenario {
        final JsonNode expected;
        final JiraClient client;
        final IssueChangeFetcher fetcher;
        final List<String> tokens = new ArrayList<>();
        final List<String> eventIds = new ArrayList<>();
        final List<String> kinds = new ArrayList<>();
        final List<String> keys = new ArrayList<>();
        final List<Boolean> hasMore = new ArrayList<>();
        final long skew;
        PollCursorState position;
        long now;
        int exchange;

        Scenario(String name, List<JsonNode> replies, IssueChangedTriggerConfiguration configuration, long skew)
                throws IOException {
            this.expected = cases().required("scenarios").required(name);
            this.skew = skew;
            JsonNode requests = expected.required("requests");
            assertEquals(replies.size(), requests.size());
            client = new JiraClient("https://api.atlassian.com", CLOUD, 0, call -> new JiraCredentials(
                    "fixture-id", new SecretString("fixture-secret"), new SecretString("fixture-access"),
                    new SecretString("fixture-refresh")), request -> {
                        JsonNode expectedRequest = requests.get(exchange);
                        String jql = expectedRequest.required("jql").asText();
                        assertEquals("POST", request.getMethod());
                        assertEquals("https://api.atlassian.com/ex/jira/" + CLOUD + "/rest/api/3/search/jql", request.getUrl());
                        assertEquals("Bearer fixture-access", request.getHeaders().get("Authorization"));
                        ObjectNode outbound = JiraClient.JSON.createObjectNode().put("jql", jql).put("maxResults", 100);
                        outbound.set("fields", JiraClient.JSON.valueToTree(jql.endsWith("DESC")
                                ? Collections.singletonList("updated") : JiraIssueWire.STANDARD_FIELDS));
                        String token = expectedRequest.required("nextPageToken").asText();
                        if (!token.isEmpty()) outbound.put("nextPageToken", token);
                        assertEquals(outbound, JiraClient.JSON.readTree(request.getBody()));
                        String date = DateTimeFormatter.RFC_1123_DATE_TIME.format(Instant.ofEpochMilli(now).atOffset(ZoneOffset.UTC));
                        return ProviderHttpResponse.buffered(expectedRequest.required("status").asInt(),
                                new ProviderHttpHeaders(Collections.singletonMap("Date", Collections.singletonList(date))),
                                replies.get(exchange++).toString().getBytes(StandardCharsets.UTF_8));
                    });
            fetcher = fetcher(configuration);
        }

        IssueChangeFetcher fetcher(IssueChangedTriggerConfiguration configuration) {
            Clock clock = new Clock() {
                @Override public ZoneId getZone() { return ZoneOffset.UTC; }
                @Override public Clock withZone(ZoneId zone) { return this; }
                @Override public Instant instant() { return Instant.ofEpochMilli(now + skew); }
            };
            return new IssueChangeFetcher(client, CONNECTION, configuration, clock);
        }

        void poll(long... times) throws Exception {
            for (long time : times) {
                now = time;
                IssueChangeFetcher.Page next = fetcher.fetch(new TriggerContext(), position);
                if (position != null) hasMore.add(next.hasMore);
                position = PollCursorState.newBuilder().token(next.token).build();
                tokens.add(next.token);
                for (TriggerEvent<IssueChangedEvent> event : next.events) {
                    eventIds.add(event.getId());
                    keys.add(event.getPayload().issue.key);
                    kinds.add(event.getPayload().changeKind);
                }
            }
        }

        void verify() {
            assertEquals(expected.required("tokens"), JiraClient.JSON.valueToTree(tokens));
            assertEquals(expected.required("eventIds"), JiraClient.JSON.valueToTree(eventIds));
            assertEquals(expected.required("keys"), JiraClient.JSON.valueToTree(keys));
            assertEquals(expected.required("kinds"), JiraClient.JSON.valueToTree(kinds));
            assertEquals(expected.required("hasMore"), JiraClient.JSON.valueToTree(hasMore));
            assertEquals(expected.required("requests").size(), exchange);
        }
    }
}
