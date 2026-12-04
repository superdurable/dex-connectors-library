// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.trigger.*;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.net.URI;
import java.net.URLDecoder;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class FreshdeskTriggerWorkerTest {
    private static final String CONNECTOR = "freshdesk";
    private static final String BINDING = "support-ticket-changed";
    private static final String BASELINE = "2026-01-01T12:00:00Z";
    private static final String WINDOW = "2026-01-01T11:59:00Z";
    private static final String NEW_TIME = "2026-01-01T12:00:03Z";
    private static final String SERVER_DATE = "Thu, 01 Jan 2026 12:00:00 GMT";
    private static final String GO_CURSOR =
            "{\"updatedSince\":\"2026-01-01T12:00:00Z\",\"delivered\":[\"1201@1767268795\"]}";
    @TempDir Path directory;

    @Test
    void seedsResumesAStoredCursorAndDeliversOneFreshdeskChange() throws Exception {
        Fixture fixture = new Fixture();
        FreshdeskClient provider =
                new FreshdeskClient(
                        "https://support.freshdesk.com/api/v2",
                        0,
                        call -> new SecretString(ConnectorConformanceTest.TOKEN),
                        fixture);
        Project project = new Project();
        TicketChangedFlow flow = new TicketChangedFlow();
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        directory.resolve("blobs").toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address))) {
            FutureTask<Void> serving;
            try (Worker worker =
                    new Worker(
                            registry,
                            cache,
                            WorkerOptions.newBuilder().serverAddress(address).build())) {
                serving =
                        new FutureTask<>(
                                () -> {
                                    worker.start();
                                    return null;
                                });
                new Thread(serving, "freshdesk-trigger-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(15));
                verifyFlow(project, provider, client, flow);
            }
            serving.get(15, TimeUnit.SECONDS);
        }
        assertTrue(fixture.replies.isEmpty());
    }

    private void verifyFlow(
            Project project, FreshdeskClient provider, Client client, TicketChangedFlow flow)
            throws Exception {
        TriggerContext context = new TriggerContext();
        AtomicInteger delivered = new AtomicInteger();
        String prefix = "freshdesk-trigger-" + UUID.randomUUID() + "-";
        TriggerTarget<TicketChangedEvent> target =
                DexTriggerTargets.newDexFlowTriggerTarget(
                        client,
                        flow,
                        event -> {
                            delivered.incrementAndGet();
                            return true;
                        },
                        event -> prefix + event.getId(),
                        TriggerEvent::getPayload,
                        null);

        LoadedProject initial = project.open();
        PollCursorStore initialCursor = initial.pollCursorStore(project.cursorKey);
        assertNotNull(
                ProjectTicketChanges.projectBinding(initial, provider, CONNECTOR, BINDING, target));
        assertFalse(
                source(provider, initialCursor)
                        .pollPage(context, durable(initial, project.inboxKey, target)));
        PollCursorStore.PollCursorRecord seededRecord = initialCursor.readPollCursor();
        PollCursorState seeded = seededRecord.getState();
        JsonNode token = FreshdeskClient.JSON.readTree(seeded.getToken());
        assertEquals(FreshdeskClient.JSON.readTree(GO_CURSOR), token);
        assertEquals(0, delivered.get());

        initialCursor.replacePollCursor(
                seededRecord.getRevision(),
                PollCursorState.newBuilder()
                        .token(GO_CURSOR)
                        .seededAtUnixMs(seeded.getSeededAtUnixMs())
                        .committedAtUnixMs(seeded.getCommittedAtUnixMs())
                        .commitCount(seeded.getCommitCount())
                        .build());
        LoadedProject restored = project.open();
        PollCursorStore restoredCursor = restored.pollCursorStore(project.cursorKey);
        TicketChangeSource source = source(provider, restoredCursor);
        TriggerTarget<TicketChangedEvent> durable = durable(restored, project.inboxKey, target);
        assertFalse(source.pollPage(context, durable));
        assertEquals(1, restoredCursor.readPollCursor().getState().getResetCount());
        assertFalse(source.pollPage(context, durable));
        long commits = restoredCursor.readPollCursor().getState().getCommitCount();
        assertEquals(3, commits);
        assertFalse(source.pollPage(context, durable));
        assertEquals(commits, restoredCursor.readPollCursor().getState().getCommitCount());
        assertEquals(1, delivered.get());
        assertTrue(restored.triggerInbox(project.inboxKey).pending().isEmpty());

        String flowId =
                prefix + "freshdesk-ticket-1202-" + Instant.parse(NEW_TIME).getEpochSecond();
        FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(15));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        TicketChangedEvent event = result.getSingleOutput(TicketChangedEvent.class);
        assertEquals(1202, event.ticket.id);
        assertEquals(TicketChangeKind.CREATED, event.changeKind);
    }

    private static TicketChangeSource source(FreshdeskClient client, PollCursorStore cursor) {
        TicketChangedTriggerConfiguration configuration =
                new TicketChangedTriggerConfiguration(
                        Collections.singletonList(TicketChangeKind.CREATED));
        return new TicketChangeSource(
                new TicketChangeFetcher(
                        client, new ConnectionRef(CONNECTOR, CONNECTOR), configuration),
                cursor,
                client.pollInterval,
                client.pollQuota,
                true);
    }

    private static TriggerTarget<TicketChangedEvent> durable(
            LoadedProject project, TriggerInboxKey key, TriggerTarget<TicketChangedEvent> target)
            throws IOException {
        return new DurableTriggerTarget<>(
                project.triggerInbox(key),
                target,
                (type, data) -> FreshdeskClient.JSON.readValue(data, TicketChangedEvent.class),
                null,
                null);
    }

    private static final class Project {
        final InMemoryObjectStore objects = new InMemoryObjectStore();
        final Scope scope = new Scope("freshdesk-trigger", "preview");
        final PollCursorKey cursorKey =
                new PollCursorKey(CONNECTOR, CONNECTOR, "ticketChanged", BINDING);
        final TriggerInboxKey inboxKey =
                new TriggerInboxKey(CONNECTOR, CONNECTOR, "ticketChanged", BINDING);
        final SnapshotRef snapshot;

        Project() throws IOException {
            ObjectNode settings =
                    FreshdeskClient.JSON
                            .createObjectNode()
                            .put("domain", "support")
                            .put("pollInterval", 10000000000L);
            ConnectionConfiguration connection =
                    new ConnectionConfiguration(
                            CONNECTOR,
                            CONNECTOR,
                            "github.com/superdurable/dex-connectors-library/connectors/freshworks/freshdesk/go",
                            CONNECTOR,
                            settings);
            ObjectNode binding =
                    FreshdeskClient.JSON
                            .createObjectNode()
                            .put("connectorId", CONNECTOR)
                            .put("connectionName", CONNECTOR)
                            .put("triggerName", "ticketChanged")
                            .put("bindingName", BINDING);
            binding.putObject("configuration").putArray("changeKinds").add("created");
            ConfigurationStore store = new ConfigurationStore(objects, scope);
            Configuration configured =
                    store.writeConfiguration(
                                    0,
                                    Configuration.newBuilder(scope, 1)
                                            .addConnection(connection)
                                            .addTriggerBinding(binding)
                                            .build())
                            .getConfiguration();
            snapshot = store.freezeConfiguration(configured.getRevision());
        }

        LoadedProject open() throws IOException {
            return ProjectConfigurationLoader.loadProjectFromObjectStore(
                    objects, scope, snapshot, null);
        }
    }

    private static final class Fixture implements ProviderHttpTransport {
        final Queue<Reply> replies = new ArrayDeque<>();

        Fixture() {
            JsonNode old = ticket(1201, "2025-12-01T00:00:00Z", "2026-01-01T11:59:55Z");
            JsonNode updated = ticket(1201, "2025-12-01T00:00:00Z", NEW_TIME);
            JsonNode created = ticket(1202, NEW_TIME, NEW_TIME);
            String overlap = FreshdeskClient.JSON.createArrayNode().add(old).toString();
            String changes =
                    FreshdeskClient.JSON
                            .createArrayNode()
                            .add(old)
                            .add(updated)
                            .add(created)
                            .toString();
            replies.add(new Reply(null, 200, "[]"));
            replies.add(new Reply(WINDOW, 200, overlap));
            replies.add(new Reply(WINDOW, 400, "{}"));
            replies.add(new Reply(null, 200, "[]"));
            replies.add(new Reply(WINDOW, 200, overlap));
            replies.add(new Reply(WINDOW, 200, changes));
            replies.add(new Reply("2026-01-01T11:59:03Z", 200, changes));
        }

        @Override
        public ProviderHttpResponse send(ProviderHttpRequest request) throws IOException {
            Reply reply = replies.remove();
            assertEquals("GET", request.getMethod());
            URI url = URI.create(request.getUrl());
            assertEquals("/api/v2/tickets", url.getPath());
            Map<String, String> params = new HashMap<>();
            for (String field : url.getRawQuery().split("&")) {
                String[] pair = field.split("=", 2);
                params.put(pair[0], URLDecoder.decode(pair[1], "UTF-8"));
            }
            assertEquals("1", params.get("page"));
            assertEquals("100", params.get("per_page"));
            assertEquals("updated_at", params.get("order_by"));
            assertEquals("asc", params.get("order_type"));
            assertEquals(5, params.size());
            if (reply.window != null) assertEquals(reply.window, params.get("updated_since"));
            else assertNotNull(Instant.parse(params.get("updated_since")));
            assertEquals(
                    "Basic ZnJlc2hkZXNrVGVzdEtleTAxMjM0NTY3ODk6WA==",
                    request.getHeaders().get("Authorization"));
            ProviderHttpHeaders headers =
                    new ProviderHttpHeaders(
                            Collections.singletonMap(
                                    "Date", Collections.singletonList(SERVER_DATE)));
            return ProviderHttpResponse.buffered(
                    reply.status,
                    headers,
                    reply.body.getBytes(java.nio.charset.StandardCharsets.UTF_8));
        }
    }

    private static JsonNode ticket(long id, String created, String updated) {
        return FreshdeskClient.JSON
                .createObjectNode()
                .put("id", id)
                .put("status", 2)
                .put("priority", 1)
                .put("created_at", created)
                .put("updated_at", updated);
    }

    private static final class Reply {
        final String window;
        final int status;
        final String body;

        Reply(String window, int status, String body) {
            this.window = window;
            this.status = status;
            this.body = body;
        }
    }
}
