// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

@Tag("dex-dev")
class ResourceFlowsTest {
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void registeredResourceFlowsReadTheConfiguredOrigin(@TempDir Path cacheDirectory)
            throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (ResourceApi api = new ResourceApi()) {
            ResourceQueries queries =
                    ResourceQueries.fromProject(project(api.origin()), "basecamp");
            List<Flow<?>> registered = AccountDirectoryWorker.resourceFlows(queries);
            Map<Class<?>, Flow<?>> flows = new HashMap<>();
            for (Flow<?> flow : registered) flows.put(flow.getClass(), flow);
            Registry registry = new Registry(registered);
            FutureTask<Void> serving;
            try (BlobCache cache =
                            BlobCache.open(
                                    new BlobCacheConfig(cacheDirectory.toString(), 16L << 20));
                    Client client = new Client(registry, cache, new ClientOptions(address));
                    Worker worker =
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
                new Thread(serving, "basecamp-resource-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                verify(
                        client,
                        ListProjectsFlow.class.cast(flows.get(ListProjectsFlow.class)),
                        ListProjectsInput.class,
                        ProjectsPage.class,
                        api.scenarios.get("listProjects"));
                verify(
                        client,
                        GetProjectFlow.class.cast(flows.get(GetProjectFlow.class)),
                        GetProjectInput.class,
                        Project.class,
                        api.scenarios.get("getProject"));
                verify(
                        client,
                        ListTodosFlow.class.cast(flows.get(ListTodosFlow.class)),
                        ListTodosInput.class,
                        TodosPage.class,
                        api.scenarios.get("listTodos"));
                verify(
                        client,
                        GetTodoFlow.class.cast(flows.get(GetTodoFlow.class)),
                        GetTodoInput.class,
                        Todo.class,
                        api.scenarios.get("getTodo"));
                verify(
                        client,
                        ListPeopleFlow.class.cast(flows.get(ListPeopleFlow.class)),
                        ListPeopleInput.class,
                        PeoplePage.class,
                        api.scenarios.get("listPeople"));
                verify(
                        client,
                        ListProjectPeopleFlow.class.cast(flows.get(ListProjectPeopleFlow.class)),
                        ListProjectPeopleInput.class,
                        PeoplePage.class,
                        api.scenarios.get("listProjectPeople"));
                verify(
                        client,
                        GetPersonFlow.class.cast(flows.get(GetPersonFlow.class)),
                        GetPersonInput.class,
                        Person.class,
                        api.scenarios.get("getPerson"));
                verify(
                        client,
                        ListTodoListsFlow.class.cast(flows.get(ListTodoListsFlow.class)),
                        ListTodoListsInput.class,
                        TodoListsPage.class,
                        api.scenarios.get("listTodoLists"));
                verify(
                        client,
                        GetTodoListFlow.class.cast(flows.get(GetTodoListFlow.class)),
                        GetTodoListInput.class,
                        TodoList.class,
                        api.scenarios.get("getTodoList"));
                verify(
                        client,
                        ListMessagesFlow.class.cast(flows.get(ListMessagesFlow.class)),
                        ListMessagesInput.class,
                        MessagesPage.class,
                        api.scenarios.get("listMessages"));
                verify(
                        client,
                        GetMessageFlow.class.cast(flows.get(GetMessageFlow.class)),
                        GetMessageInput.class,
                        Message.class,
                        api.scenarios.get("getMessage"));
                verify(
                        client,
                        ListScheduleEntriesFlow.class.cast(
                                flows.get(ListScheduleEntriesFlow.class)),
                        ListScheduleEntriesInput.class,
                        ScheduleEntriesPage.class,
                        api.scenarios.get("listScheduleEntries"));
                verify(
                        client,
                        GetScheduleEntryFlow.class.cast(flows.get(GetScheduleEntryFlow.class)),
                        GetScheduleEntryInput.class,
                        ScheduleEntry.class,
                        api.scenarios.get("getScheduleEntry"));
            }
            serving.get(30, TimeUnit.SECONDS);
            assertEquals(14, api.requests.get());
            assertNull(api.unexpected.get());
        }
    }

    private static <I> void verify(
            Client client, Flow<I> flow, Class<I> input, Class<?> output, JsonNode scenario)
            throws Exception {
        String id = flow.getFlowType() + "-" + UUID.randomUUID();
        client.startFlow(flow, id, JSON.treeToValue(scenario.required("input"), input));
        FlowResult result = client.waitForFlow(id, Duration.ofSeconds(30));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        assertEquals(
                scenario.required("expected").required("output"),
                JSON.valueToTree(result.getSingleOutput(output)));
    }

    private static LoadedProject project(String origin) throws Exception {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("resource-reads", "preview");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        ObjectNode material =
                JSON.createObjectNode()
                        .put("oauth_client_id", "synthetic-client-id")
                        .put("oauth_client_secret", "synthetic-secret")
                        .put("access_token", "test-basecamp-token")
                        .put("refresh_token", "test-refresh-token");
        connections.replaceCredential(
                new ConnectionKey("basecamp", "basecamp"),
                0,
                new CredentialMaterial(
                        material,
                        Rfc3339NanoTimestamp.fromInstant(Instant.now().plusSeconds(3600)),
                        "oauth2"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ObjectNode settings = JSON.createObjectNode().put("apiBaseUrl", origin);
        configs.writeConfiguration(
                0,
                Configuration.newBuilder(scope, 1)
                        .addConnection(
                                new ConnectionConfiguration(
                                        "basecamp", "basecamp", "example", "basecamp", settings))
                        .build());
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(1), null);
    }

    private static final class ResourceApi implements AutoCloseable {
        final Map<String, JsonNode> scenarios = new HashMap<>();
        final Map<String, JsonNode> responses = new HashMap<>();
        final AtomicInteger requests = new AtomicInteger();
        final AtomicReference<String> unexpected = new AtomicReference<>();
        final HttpServer server;

        ResourceApi() throws Exception {
            Path fixture =
                    Paths.get(
                            System.getenv()
                                    .getOrDefault(
                                            "CONNECTOR_CONFORMANCE_FIXTURE",
                                            "../../../conformance/connectors/basecamp/scenarios.json"));
            for (JsonNode scenario : JSON.readTree(fixture.toFile()).required("scenarios")) {
                String name = scenario.required("operation").asText();
                if (!(name.startsWith("get") || name.startsWith("list"))
                        || name.equals("listAccounts")) continue;
                if (!scenario.path("expected").path("failureKind").asText().isEmpty()
                        || scenario.path("exchanges").size() != 1) continue;
                if (scenarios.putIfAbsent(name, scenario) != null) continue;
                JsonNode response = scenario.path("exchanges").get(0);
                responses.put(response.required("path").asText(), response);
            }
            assertEquals(13, scenarios.size());
            server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
            server.createContext("/", this::respond);
            server.start();
        }

        String origin() {
            return "http://127.0.0.1:" + server.getAddress().getPort();
        }

        void respond(HttpExchange request) throws IOException {
            String path = request.getRequestURI().toASCIIString();
            JsonNode response = responses.get(path);
            int index = requests.getAndIncrement();
            boolean valid =
                    response != null
                            && request.getRequestMethod().equals("GET")
                            && "Bearer test-basecamp-token"
                                    .equals(request.getRequestHeaders().getFirst("Authorization"))
                            && "Dex Connector (support@superdurable.io)"
                                    .equals(request.getRequestHeaders().getFirst("User-Agent"));
            if (!valid) unexpected.set(path);
            int status = valid ? (index == 0 ? 503 : 200) : 400;
            byte[] bytes =
                    status == 200
                            ? response.required("body").asText().getBytes(StandardCharsets.UTF_8)
                            : new byte[0];
            try {
                request.sendResponseHeaders(status, bytes.length);
                request.getResponseBody().write(bytes);
            } finally {
                request.close();
            }
        }

        public void close() {
            server.stop(0);
        }
    }
}
