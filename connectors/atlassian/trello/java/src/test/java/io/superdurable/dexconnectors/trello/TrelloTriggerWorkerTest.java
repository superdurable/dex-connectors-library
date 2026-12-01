// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.ConnectorUIUnit;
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
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class TrelloTriggerWorkerTest {
    private static final String CONNECTOR = "trello";
    private static final String BINDING = "board-card-changes";
    private static final String BOARD = CardActionFetcherTest.BOARD;
    private static final String BASELINE_ID = "6ae851100000000000001001";
    private static final String NEW_ID = "6ae851110000000000001002";
    private static final String CARD = "6512f0a1c2d3e4f5a6b73001";
    private static final String WINDOW = "2026-11-02T08:59:00.000Z";
    private static final String GO_CURSOR =
            "{\"boardId\":\""
                    + BOARD
                    + "\",\"watermark\":\"2026-11-02T09:00:00.000Z\",\"seenActionIds\":[\""
                    + BASELINE_ID
                    + "\"]}";
    @TempDir Path directory;

    @Test
    void seedsResumesAStoredCursorAndDeliversOneTrelloChange() throws Exception {
        Fixture fixture = new Fixture();
        TrelloClient provider = CardActionFetcherTest.client(fixture);
        ConnectorUIUnit field =
                CardChangedFlow.cardChangedBinding().getConfigurationUI().getUnits().get(0);
        assertEquals("boardInput", field.getUnitId());
        assertTrue(field.isRequired());
        assertEquals("/boardId", field.getBindings().get(0).getJsonPointer());
        assertTrue(field.getDescription().contains("https://trello.com/b/"));
        assertTrue(field.getDescription().contains("A blank board prevents"));
        Project project = new Project();
        CardChangedFlow flow = new CardChangedFlow();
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
                new Thread(serving, "trello-trigger-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(15));
                verifyFlow(project, provider, client, flow);
            }
            serving.get(15, TimeUnit.SECONDS);
        }
        assertTrue(fixture.replies.isEmpty());
    }

    private void verifyFlow(
            Project project, TrelloClient provider, Client client, CardChangedFlow flow)
            throws Exception {
        TriggerContext context = new TriggerContext();
        AtomicInteger delivered = new AtomicInteger();
        String prefix = "trello-trigger-" + UUID.randomUUID() + "-";
        TriggerTarget<CardChangedEvent> target =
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
                ProjectCardChanges.projectBinding(initial, provider, CONNECTOR, BINDING, target));
        assertFalse(
                source(provider, initialCursor)
                        .pollPage(context, durable(initial, project.inboxKey, target)));
        PollCursorStore.PollCursorRecord seededRecord = initialCursor.readPollCursor();
        PollCursorState seeded = seededRecord.getState();
        JsonNode token = TrelloClient.JSON.readTree(seeded.getToken());
        assertEquals(TrelloClient.JSON.readTree(GO_CURSOR), token);
        assertEquals(0, delivered.get());

        LoadedProject restored = project.open();
        PollCursorStore restoredCursor = restored.pollCursorStore(project.cursorKey);
        CardChangeSource source = source(provider, restoredCursor);
        TriggerTarget<CardChangedEvent> durable = durable(restored, project.inboxKey, target);
        assertFalse(source.pollPage(context, durable));
        assertEquals(1, restoredCursor.readPollCursor().getState().getResetCount());
        assertFalse(source.pollPage(context, durable));
        long commits = restoredCursor.readPollCursor().getState().getCommitCount();
        assertEquals(3, commits);
        assertFalse(source.pollPage(context, durable));
        assertEquals(commits, restoredCursor.readPollCursor().getState().getCommitCount());
        assertEquals(1, delivered.get());
        assertTrue(restored.triggerInbox(project.inboxKey).pending().isEmpty());

        String flowId = prefix + "trello-action-" + NEW_ID;
        FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(15));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        CardChangedEvent event = result.getSingleOutput(CardChangedEvent.class);
        assertEquals(NEW_ID, event.actionId);
        assertEquals(CARD, event.card.id);
        assertEquals("commentCard", event.actionType);
        assertEquals("Part ordered.", event.commentText);
    }

    private static CardChangeSource source(TrelloClient client, PollCursorStore cursor) {
        CardChangedTriggerConfiguration configuration = new CardChangedTriggerConfiguration(BOARD);
        return new CardChangeSource(
                new CardActionFetcher(
                        client, new ConnectionRef(CONNECTOR, CONNECTOR), configuration),
                cursor,
                client.pollInterval,
                client.pollQuota,
                true);
    }

    private static TriggerTarget<CardChangedEvent> durable(
            LoadedProject project, TriggerInboxKey key, TriggerTarget<CardChangedEvent> target)
            throws IOException {
        return new DurableTriggerTarget<>(
                project.triggerInbox(key),
                target,
                (type, data) -> TrelloClient.JSON.readValue(data, CardChangedEvent.class),
                null,
                null);
    }

    private static final class Project {
        final InMemoryObjectStore objects = new InMemoryObjectStore();
        final Scope scope = new Scope("trello-trigger", "preview");
        final PollCursorKey cursorKey =
                new PollCursorKey(CONNECTOR, CONNECTOR, "cardChanged", BINDING);
        final TriggerInboxKey inboxKey =
                new TriggerInboxKey(CONNECTOR, CONNECTOR, "cardChanged", BINDING);
        final SnapshotRef snapshot;

        Project() throws IOException {
            ObjectNode settings =
                    TrelloClient.JSON
                            .createObjectNode()
                            .put("endpoint", "https://api.trello.com/1")
                            .put("pollInterval", 10000000000L);
            ConnectionConfiguration connection =
                    new ConnectionConfiguration(
                            CONNECTOR,
                            CONNECTOR,
                            "github.com/superdurable/dex-connectors-library/connectors/atlassian/trello/go",
                            CONNECTOR,
                            settings);
            ObjectNode binding =
                    TrelloClient.JSON
                            .createObjectNode()
                            .put("connectorId", CONNECTOR)
                            .put("connectionName", CONNECTOR)
                            .put("triggerName", "cardChanged")
                            .put("bindingName", BINDING);
            binding.putObject("configuration").put("boardId", BOARD);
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
            JsonNode baseline = action(BASELINE_ID, "createCard", "2026-11-02T09:00:00.000Z");
            ObjectNode comment = action(NEW_ID, "commentCard", "2026-11-02T09:00:01.000Z");
            ((ObjectNode) comment.get("data")).put("text", "Part ordered.");
            String old = TrelloClient.JSON.createArrayNode().add(baseline).toString();
            String changes =
                    TrelloClient.JSON.createArrayNode().add(comment).add(baseline).toString();
            replies.add(new Reply(null, 200, old));
            replies.add(new Reply(WINDOW, 400, "invalid since"));
            replies.add(new Reply(null, 200, old));
            replies.add(new Reply(WINDOW, 200, changes));
            replies.add(new Reply("2026-11-02T08:59:01.000Z", 200, changes));
        }

        @Override
        public ProviderHttpResponse send(ProviderHttpRequest request) throws IOException {
            Reply reply = replies.remove();
            assertEquals("GET", request.getMethod());
            URI url = URI.create(request.getUrl());
            assertEquals("/1/boards/" + BOARD + "/actions", url.getPath());
            Map<String, String> params = new HashMap<>();
            for (String field : url.getRawQuery().split("&")) {
                String[] pair = field.split("=", 2);
                params.put(pair[0], URLDecoder.decode(pair[1], "UTF-8"));
            }
            assertEquals(reply.window, params.get("since"));
            assertEquals("500", params.get("limit"));
            assertEquals(
                    CardActionFetcherTest.AUTHORIZATION, request.getHeaders().get("Authorization"));
            return CardActionFetcherTest.reply(reply.status, reply.body, null);
        }
    }

    private static ObjectNode action(String id, String type, String date) {
        ObjectNode action =
                TrelloClient.JSON
                        .createObjectNode()
                        .put("id", id)
                        .put("type", type)
                        .put("date", date);
        ObjectNode data = action.putObject("data");
        data.putObject("card").put("id", CARD);
        data.putObject("board").put("id", BOARD);
        return action;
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
