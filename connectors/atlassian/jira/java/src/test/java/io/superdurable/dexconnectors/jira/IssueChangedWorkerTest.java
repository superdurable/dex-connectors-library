// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import io.superdurable.dex.BlobCache;
import io.superdurable.dex.BlobCacheConfig;
import io.superdurable.dex.Client;
import io.superdurable.dex.ClientOptions;
import io.superdurable.dex.Flow;
import io.superdurable.dex.FlowResult;
import io.superdurable.dex.FlowStatus;
import io.superdurable.dex.Registry;
import io.superdurable.dex.exceptions.FlowNotFoundException;
import io.superdurable.dexconnectors.sdk.ConnectorUIUnit;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.TriggerContext;
import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

@Tag("dex-dev")
class IssueChangedWorkerTest {
    private static final String CLOUD = ConnectorConformanceTest.CLOUD;
    private static final String BINDING = "watched-issue-changes";
    private static final PollCursorKey CURSOR_KEY = new PollCursorKey("jira", "jira", "issueChanged", BINDING);
    @TempDir Path directory;

    @Test void resumesTheSavedSearchAcrossAWorkerRestart() throws Exception {
        auditPicker();
        long now = Instant.now().toEpochMilli();
        SiteSearch provider = new SiteSearch(Long.toString(now), Long.toString(now + 1), now - 10_000);
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/", provider::handle);
        server.start();
        try {
            String endpoint = "http://127.0.0.1:" + server.getAddress().getPort();
            JiraTestProject project = project(endpoint);
            String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
            Registry registry = new Registry(Collections.<Flow<?>>singletonList(new IssueChangedFlow()));
            try (BlobCache cache = BlobCache.open(new BlobCacheConfig(directory.resolve("observer").toString(), 16L << 20));
                    Client observer = new Client(registry, cache, new ClientOptions(address))) {
                LoadedProject initial = project.open();
                withWorker(initial, directory.resolve("seed"), () -> {
                    awaitCommit(initial.pollCursorStore(CURSOR_KEY), 1);
                    assertAbsent(observer, provider.firstIssue, provider.baseline);
                });
                LoadedProject restored = project.open();
                withWorker(restored, directory.resolve("resumed"), () -> {
                    awaitCommit(restored.pollCursorStore(CURSOR_KEY), 4);
                    IssueChangedFlow.IssueChangeInput edited = awaitFlow(observer, provider.firstIssue, provider.baseline + 2000);
                    assertEquals("updated", edited.changeKind);
                    assertEquals("OPS-1", edited.issueKey);
                    IssueChangedFlow.IssueChangeInput created = awaitFlow(observer, provider.secondIssue, provider.baseline + 2100);
                    assertEquals("created", created.changeKind);
                    assertEquals("OPS-2", created.issueKey);
                    assertAbsent(observer, provider.firstIssue, provider.baseline);
                });
                verifyState(restored);
            }
            provider.verify();
        } finally {
            server.stop(0);
        }
    }

    private static void verifyState(LoadedProject project) throws Exception {
        PollCursorState state = project.pollCursorStore(CURSOR_KEY).readPollCursor().getState();
        JsonNode cursor = JiraClient.JSON.readTree(state.getToken());
        assertEquals(4, state.getCommitCount());
        assertEquals(0, state.getResetCount());
        assertEquals(CLOUD, cursor.required("cloudId").asText());
        assertEquals("id:10000", cursor.required("project").asText());
        assertFalse(cursor.has("pageToken"));
        assertEquals(3, cursor.required("seenVersions").size());
        assertNull(state.getSnapshot());
        assertTrue(project.triggerInbox(new TriggerInboxKey("jira", "jira", "issueChanged", BINDING))
                .pending().isEmpty());
    }

    private static void auditPicker() {
        ConnectorUIUnit field = IssueChangedFlow.issueChangedBinding().getConfigurationUI().getUnits().get(0);
        assertEquals("projectPicker", field.getUnitId());
        assertFalse(field.isRequired());
        List<String> outputs = Arrays.asList("projectId", "projectKey", "projectName");
        assertEquals(outputs.size(), field.getBindings().size());
        for (int index = 0; index < outputs.size(); index++) {
            assertEquals(outputs.get(index), field.getBindings().get(index).getPort());
            assertEquals("/" + outputs.get(index), field.getBindings().get(index).getJsonPointer());
        }
        assertTrue(field.getDescription().contains("https://<your-site>.atlassian.net"));
        assertTrue(field.getDescription().contains("non-secret"));
        assertTrue(field.getDescription().contains("blank to watch every browsable project"));
    }

    private static JiraTestProject project(String endpoint) throws IOException {
        ObjectNode settings = JiraClient.JSON.createObjectNode()
                .put("connectorId", "jira").put("connectionName", "jira")
                .put("triggerName", "issueChanged").put("bindingName", BINDING);
        settings.putObject("configuration").put("projectKey", "OPS").put("projectId", "10000").put("projectName", "Operations");
        ObjectNode keys = JiraClient.JSON.createObjectNode().put("oauth_client_id", "fixture-client")
                .put("oauth_client_secret", "fixture-secret").put("access_token", ConnectorConformanceTest.ACCESS)
                .put("refresh_token", "fixture-refresh");
        return new JiraTestProject(endpoint, CLOUD, keys, Instant.now().plus(Duration.ofHours(1)),
                Duration.ofSeconds(5).toNanos(), settings);
    }

    private static void withWorker(LoadedProject project, Path cache, Verification verify) throws Exception {
        TriggerContext context = new TriggerContext();
        FutureTask<Void> running = new FutureTask<>(() -> {
            IssueChangedFlow.serve(project, context, cache);
            return null;
        });
        new Thread(running, "jira-issue-change-test").start();
        try {
            verify.run();
        } finally {
            context.getCancellation().cancel();
            running.get(20, TimeUnit.SECONDS);
        }
    }

    private static void awaitCommit(PollCursorStore cursor, long target) throws Exception {
        long end = System.nanoTime() + Duration.ofSeconds(30).toNanos();
        while (System.nanoTime() < end) {
            PollCursorState state = cursor.readPollCursor().getState();
            if (state != null && state.getCommitCount() >= target) return;
            TimeUnit.MILLISECONDS.sleep(50);
        }
        fail("Jira cursor did not reach commit " + target);
    }

    private static IssueChangedFlow.IssueChangeInput awaitFlow(Client observer, String issueId, long updated)
            throws InterruptedException {
        String flowId = flowId(issueId, updated);
        long end = System.nanoTime() + Duration.ofSeconds(12).toNanos();
        while (true) {
            try {
                FlowResult result = observer.waitForFlow(flowId, Duration.ofSeconds(2));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                IssueChangedFlow.IssueChangeInput event = result.getSingleOutput(IssueChangedFlow.IssueChangeInput.class);
                assertEquals(issueId, event.issueId);
                assertEquals(Instant.ofEpochMilli(updated), Instant.parse(event.updatedAt));
                assertEquals(CLOUD, event.cloudId);
                return event;
            } catch (FlowNotFoundException waiting) {
                if (System.nanoTime() >= end) throw waiting;
                TimeUnit.MILLISECONDS.sleep(50);
            }
        }
    }

    private static void assertAbsent(Client observer, String issueId, long updated) {
        assertThrows(FlowNotFoundException.class, () -> observer.waitForFlow(flowId(issueId, updated), Duration.ofSeconds(1)));
    }

    private static String flowId(String issueId, long updated) {
        String version = CLOUD + "\0" + issueId + "\0" + updated;
        try {
            byte[] digest = java.security.MessageDigest.getInstance("SHA-256")
                    .digest(version.getBytes(StandardCharsets.UTF_8));
            StringBuilder id = new StringBuilder("java-jira-");
            for (int index = 0; index < 16; index++) {
                id.append(Character.forDigit(digest[index] >>> 4 & 15, 16));
                id.append(Character.forDigit(digest[index] & 15, 16));
            }
            return id.toString();
        } catch (java.security.NoSuchAlgorithmException unavailable) {
            throw new AssertionError(unavailable);
        }
    }

    @FunctionalInterface
    private interface Verification {
        void run() throws Exception;
    }

    private static final class SiteSearch {
        final String firstIssue;
        final String secondIssue;
        final long baseline;
        final List<String> tokens = new ArrayList<>();
        final List<Long> requestTimes = new ArrayList<>();
        final AtomicReference<Throwable> failure = new AtomicReference<>();

        SiteSearch(String firstIssue, String secondIssue, long baseline) {
            this.firstIssue = firstIssue;
            this.secondIssue = secondIssue;
            this.baseline = baseline;
        }

        synchronized void handle(HttpExchange request) throws IOException {
            try {
                dispatch(request);
            } catch (IOException | RuntimeException | AssertionError invalid) {
                failure.compareAndSet(null, invalid);
                respond(request, 400, "{}");
            } finally {
                request.close();
            }
        }

        private void dispatch(HttpExchange request) throws IOException {
            assertEquals("POST", request.getRequestMethod());
            assertEquals("/ex/jira/" + CLOUD + "/rest/api/3/search/jql", request.getRequestURI().getPath());
            assertEquals("Bearer " + ConnectorConformanceTest.ACCESS, request.getRequestHeaders().getFirst("Authorization"));
            JsonNode body = JiraClient.JSON.readTree(request.getRequestBody());
            assertEquals(100, body.required("maxResults").asInt());
            boolean seed = tokens.isEmpty();
            assertEquals(seed ? "project = 10000 AND updated >= -4m ORDER BY updated DESC"
                    : "project = 10000 AND updated >= -4m ORDER BY updated ASC", body.required("jql").asText());
            assertEquals(JiraClient.JSON.valueToTree(seed ? Collections.singletonList("updated")
                    : JiraIssueWire.STANDARD_FIELDS), body.required("fields"));
            String token = body.path("nextPageToken").asText();
            tokens.add(token);
            requestTimes.add(System.nanoTime());
            ObjectNode response = JiraClient.JSON.createObjectNode();
            ArrayNode issues = response.putArray("issues");
            switch (tokens.size()) {
                case 1:
                    issues.add(issue(firstIssue, "OPS-1", baseline, baseline));
                    break;
                case 2:
                    request.getResponseHeaders().set("Retry-After", "1");
                    respond(request, 429, "{}");
                    return;
                case 3:
                    response.put("nextPageToken", "expired");
                    issues.add(issue(firstIssue, "OPS-1", baseline, baseline + 2000));
                    break;
                case 4:
                    respond(request, 400, "{}");
                    return;
                case 5:
                    response.put("nextPageToken", "second");
                    issues.add(issue(firstIssue, "OPS-1", baseline, baseline + 2000));
                    break;
                case 6:
                    issues.add(issue(firstIssue, "OPS-1", baseline, baseline + 2000));
                    issues.add(issue(secondIssue, "OPS-2", baseline + 2100, baseline + 2100));
                    break;
                default: throw new AssertionError("Unscripted Jira request");
            }
            respond(request, 200, response.toString());
        }

        synchronized void verify() {
            assertNull(failure.get(), () -> String.valueOf(failure.get()));
            assertEquals(Arrays.asList("", "", "", "expired", "", "second"), tokens);
            assertTrue(requestTimes.get(2) - requestTimes.get(1) >= Duration.ofSeconds(5).toNanos());
        }

        private static ObjectNode issue(String id, String key, long created, long updated) {
            ObjectNode issue = JiraClient.JSON.createObjectNode().put("id", id).put("key", key);
            ObjectNode fields = issue.putObject("fields").put("summary", "Issue fixture")
                    .put("created", Instant.ofEpochMilli(created).toString()).put("updated", Instant.ofEpochMilli(updated).toString());
            fields.putObject("status").put("id", "1").put("name", "To Do").putObject("statusCategory").put("key", "new");
            fields.putObject("project").put("id", "10000").put("key", "OPS").put("name", "Operations");
            fields.putObject("issuetype").put("id", "10001").put("name", "Task");
            return issue;
        }

        private static void respond(HttpExchange exchange, int status, String body) throws IOException {
            byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
            exchange.getResponseHeaders().set("Content-Type", "application/json");
            exchange.sendResponseHeaders(status, bytes.length);
            try (OutputStream output = exchange.getResponseBody()) {
                output.write(bytes);
            }
        }
    }
}
