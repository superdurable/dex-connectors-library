// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class RecordFlowTest {

    @TempDir Path directory;

    @Test
    void retryListLeads() throws Exception {
        try (Fixture api = new Fixture("listLeads")) {
            LeadPage result =
                    read(
                            new ListLeadsFlow(api.client.listLeads()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListLeadsFlow.ListLeadsRequest.class),
                            LeadPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetLead() throws Exception {
        try (Fixture api = new Fixture("getLead")) {
            Lead result =
                    read(
                            new GetLeadFlow(api.client.getLead()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetLeadFlow.GetLeadRequest.class),
                            Lead.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListContacts() throws Exception {
        try (Fixture api = new Fixture("listContacts")) {
            ContactPage result =
                    read(
                            new ListContactsFlow(api.client.listContacts()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListContactsFlow.ListContactsRequest.class),
                            ContactPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetContact() throws Exception {
        try (Fixture api = new Fixture("getContact")) {
            Contact result =
                    read(
                            new GetContactFlow(api.client.getContact()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetContactFlow.GetContactRequest.class),
                            Contact.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListOpportunities() throws Exception {
        try (Fixture api = new Fixture("listOpportunities")) {
            OpportunityPage result =
                    read(
                            new ListOpportunitiesFlow(api.client.listOpportunities()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListOpportunitiesFlow.ListOpportunitiesRequest.class),
                            OpportunityPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetOpportunity() throws Exception {
        try (Fixture api = new Fixture("getOpportunity")) {
            Opportunity result =
                    read(
                            new GetOpportunityFlow(api.client.getOpportunity()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetOpportunityFlow.GetOpportunityRequest.class),
                            Opportunity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListTasks() throws Exception {
        try (Fixture api = new Fixture("listTasks")) {
            TaskPage result =
                    read(
                            new ListTasksFlow(api.client.listTasks()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListTasksFlow.ListTasksRequest.class),
                            TaskPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetTask() throws Exception {
        try (Fixture api = new Fixture("getTask")) {
            Task result =
                    read(
                            new GetTaskFlow(api.client.getTask()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetTaskFlow.GetTaskRequest.class),
                            Task.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListNotes() throws Exception {
        try (Fixture api = new Fixture("listNotes")) {
            NotePage result =
                    read(
                            new ListNotesFlow(api.client.listNotes()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListNotesFlow.ListNotesRequest.class),
                            NotePage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetNote() throws Exception {
        try (Fixture api = new Fixture("getNote")) {
            Note result =
                    read(
                            new GetNoteFlow(api.client.getNote()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetNoteFlow.GetNoteRequest.class),
                            Note.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListCalls() throws Exception {
        try (Fixture api = new Fixture("listCalls")) {
            CallPage result =
                    read(
                            new ListCallsFlow(api.client.listCalls()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListCallsFlow.ListCallsRequest.class),
                            CallPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetCall() throws Exception {
        try (Fixture api = new Fixture("getCall")) {
            CallActivity result =
                    read(
                            new GetCallFlow(api.client.getCall()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetCallFlow.GetCallRequest.class),
                            CallActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListEmails() throws Exception {
        try (Fixture api = new Fixture("listEmails")) {
            EmailPage result =
                    read(
                            new ListEmailsFlow(api.client.listEmails()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListEmailsFlow.ListEmailsRequest.class),
                            EmailPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetEmail() throws Exception {
        try (Fixture api = new Fixture("getEmail")) {
            EmailActivity result =
                    read(
                            new GetEmailFlow(api.client.getEmail()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetEmailFlow.GetEmailRequest.class),
                            EmailActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListSMS() throws Exception {
        try (Fixture api = new Fixture("listSMS")) {
            SMSPage result =
                    read(
                            new ListSMSFlow(api.client.listSMS()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListSMSFlow.ListSMSRequest.class),
                            SMSPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetSMS() throws Exception {
        try (Fixture api = new Fixture("getSMS")) {
            SMSActivity result =
                    read(
                            new GetSMSFlow(api.client.getSMS()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), GetSMSFlow.GetSMSRequest.class),
                            SMSActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListMeetings() throws Exception {
        try (Fixture api = new Fixture("listMeetings")) {
            MeetingPage result =
                    read(
                            new ListMeetingsFlow(api.client.listMeetings()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListMeetingsFlow.ListMeetingsRequest.class),
                            MeetingPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetMeeting() throws Exception {
        try (Fixture api = new Fixture("getMeeting")) {
            MeetingActivity result =
                    read(
                            new GetMeetingFlow(api.client.getMeeting()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetMeetingFlow.GetMeetingRequest.class),
                            MeetingActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    private <I, O> O read(Flow<I> flow, I input, Class<O> output) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        directory.resolve("blobs").toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address))) {
            FutureTask<Void> serving;
            O value;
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
                new Thread(serving, "close-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "close-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }

    static final class Fixture implements AutoCloseable {
        final java.util.concurrent.atomic.AtomicInteger sent =
                new java.util.concurrent.atomic.AtomicInteger();
        final com.sun.net.httpserver.HttpServer server;
        final CloseClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String fixture =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/close/scenarios.json");
            scenario =
                    java.util.stream.StreamSupport.stream(
                                    CloseClient.JSON
                                            .readTree(Paths.get(fixture).toFile())
                                            .required("scenarios")
                                            .spliterator(),
                                    false)
                            .filter(
                                    s ->
                                            operation.equals(s.path("operation").asText())
                                                    && Arrays.asList("found", "listed")
                                                            .contains(
                                                                    s.at("/expected/branch")
                                                                            .asText()))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = CloseClient.fromProject(exampleProject(origin + "/api/v1"), "close");
            server.createContext("/api/v1", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                assertEquals(
                        "Basic dGVzdC1zZWNyZXQta2V5Og==",
                        exchange.getRequestHeaders().getFirst("Authorization"));
                int attempt = sent.incrementAndGet();
                int status = attempt == 1 ? 503 : 200;
                JsonNode recorded = scenario.at("/exchanges/0");
                assertEquals("GET", exchange.getRequestMethod());
                assertEquals(
                        recorded.required("path").asText(), exchange.getRequestURI().getPath());
                Map<String, List<String>> params = new TreeMap<>();
                String query = exchange.getRequestURI().getRawQuery();
                if (query != null) {
                    for (String pair : query.split("&")) {
                        String[] parts = pair.split("=", 2);
                        params.computeIfAbsent(parts[0], k -> new ArrayList<>()).add(parts[1]);
                    }
                }
                assertEquals(
                        recorded.has("query")
                                ? recorded.get("query")
                                : CloseClient.JSON.createObjectNode(),
                        CloseClient.JSON.valueToTree(params));
                String body = recorded.required("body").asText();
                byte[] bytes = body.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                exchange.sendResponseHeaders(status, bytes.length);
                exchange.getResponseBody().write(bytes);
            } finally {
                exchange.close();
            }
        }

        public void close() {
            server.stop(0);
        }
    }

    static LoadedProject exampleProject(String origin) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("close-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_key", "test-secret-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("close", "close"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "close",
                        "close",
                        "github.com/superdurable/dex-connectors-library/connectors/close/go",
                        "close",
                        json.createObjectNode()
                                .put("baseUrl", origin)
                                .put("timeout", 0)
                                .put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
