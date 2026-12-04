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
    void registeredResourceFlowsUseTheConfiguredOrigin(@TempDir Path cacheDirectory)
            throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (ResourceApi api = new ResourceApi()) {
            LoadedProject project = project(api.origin());
            List<Flow<?>> registered =
                    AccountDirectoryWorker.resourceFlows(
                            ResourceQueries.fromProject(project, "basecamp"));
            registered.addAll(
                    AccountDirectoryWorker.actionFlows(
                            ResourceActions.fromProject(project, "basecamp")));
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
                        api.select("listProjects"));
                verify(
                        client,
                        GetProjectFlow.class.cast(flows.get(GetProjectFlow.class)),
                        GetProjectInput.class,
                        Project.class,
                        api.select("getProject"));
                verify(
                        client,
                        ListTodosFlow.class.cast(flows.get(ListTodosFlow.class)),
                        ListTodosInput.class,
                        TodosPage.class,
                        api.select("listTodos"));
                verify(
                        client,
                        GetTodoFlow.class.cast(flows.get(GetTodoFlow.class)),
                        GetTodoInput.class,
                        Todo.class,
                        api.select("getTodo"));
                verify(
                        client,
                        ListPeopleFlow.class.cast(flows.get(ListPeopleFlow.class)),
                        ListPeopleInput.class,
                        PeoplePage.class,
                        api.select("listPeople"));
                verify(
                        client,
                        ListProjectPeopleFlow.class.cast(flows.get(ListProjectPeopleFlow.class)),
                        ListProjectPeopleInput.class,
                        PeoplePage.class,
                        api.select("listProjectPeople"));
                verify(
                        client,
                        GetPersonFlow.class.cast(flows.get(GetPersonFlow.class)),
                        GetPersonInput.class,
                        Person.class,
                        api.select("getPerson"));
                verify(
                        client,
                        ListTodoListsFlow.class.cast(flows.get(ListTodoListsFlow.class)),
                        ListTodoListsInput.class,
                        TodoListsPage.class,
                        api.select("listTodoLists"));
                verify(
                        client,
                        GetTodoListFlow.class.cast(flows.get(GetTodoListFlow.class)),
                        GetTodoListInput.class,
                        TodoList.class,
                        api.select("getTodoList"));
                verify(
                        client,
                        ListMessagesFlow.class.cast(flows.get(ListMessagesFlow.class)),
                        ListMessagesInput.class,
                        MessagesPage.class,
                        api.select("listMessages"));
                verify(
                        client,
                        GetMessageFlow.class.cast(flows.get(GetMessageFlow.class)),
                        GetMessageInput.class,
                        Message.class,
                        api.select("getMessage"));
                verify(
                        client,
                        ListScheduleEntriesFlow.class.cast(
                                flows.get(ListScheduleEntriesFlow.class)),
                        ListScheduleEntriesInput.class,
                        ScheduleEntriesPage.class,
                        api.select("listScheduleEntries"));
                verify(
                        client,
                        GetScheduleEntryFlow.class.cast(flows.get(GetScheduleEntryFlow.class)),
                        GetScheduleEntryInput.class,
                        ScheduleEntry.class,
                        api.select("getScheduleEntry"));
                verify(
                        client,
                        ArchiveProjectFlow.class.cast(flows.get(ArchiveProjectFlow.class)),
                        GetProjectInput.class,
                        ProjectActionResult.class,
                        api.select("archiveProject"));
                verify(
                        client,
                        UnarchiveProjectFlow.class.cast(flows.get(UnarchiveProjectFlow.class)),
                        GetProjectInput.class,
                        ProjectActionResult.class,
                        api.select("unarchiveProject"));
                verify(
                        client,
                        TrashProjectFlow.class.cast(flows.get(TrashProjectFlow.class)),
                        GetProjectInput.class,
                        ProjectActionResult.class,
                        api.select("trashProject"));
                verify(
                        client,
                        PinMessageFlow.class.cast(flows.get(PinMessageFlow.class)),
                        GetMessageInput.class,
                        MessageActionResult.class,
                        api.select("pinMessage"));
                verify(
                        client,
                        UnpinMessageFlow.class.cast(flows.get(UnpinMessageFlow.class)),
                        GetMessageInput.class,
                        MessageActionResult.class,
                        api.select("unpinMessage"));
                verify(
                        client,
                        TrashMessageFlow.class.cast(flows.get(TrashMessageFlow.class)),
                        GetMessageInput.class,
                        MessageActionResult.class,
                        api.select("trashMessage"));
                verify(
                        client,
                        CompleteTodoFlow.class.cast(flows.get(CompleteTodoFlow.class)),
                        GetTodoInput.class,
                        TodoActionResult.class,
                        api.select("completeTodo"));
                verify(
                        client,
                        UncompleteTodoFlow.class.cast(flows.get(UncompleteTodoFlow.class)),
                        GetTodoInput.class,
                        TodoActionResult.class,
                        api.select("uncompleteTodo"));
                verify(
                        client,
                        TrashTodoFlow.class.cast(flows.get(TrashTodoFlow.class)),
                        GetTodoInput.class,
                        TodoActionResult.class,
                        api.select("trashTodo"));
                verify(
                        client,
                        TrashTodoListFlow.class.cast(flows.get(TrashTodoListFlow.class)),
                        GetTodoListInput.class,
                        TodoListActionResult.class,
                        api.select("trashTodoList"));
                verify(
                        client,
                        TrashScheduleEntryFlow.class.cast(flows.get(TrashScheduleEntryFlow.class)),
                        GetScheduleEntryInput.class,
                        ScheduleEntryActionResult.class,
                        api.select("trashScheduleEntry"));
                verify(
                        client,
                        RepositionTodoFlow.class.cast(flows.get(RepositionTodoFlow.class)),
                        RepositionTodoInput.class,
                        TodoActionResult.class,
                        api.select("repositionTodo"));
                verify(
                        client,
                        RepositionTodoListFlow.class.cast(flows.get(RepositionTodoListFlow.class)),
                        RepositionTodoListInput.class,
                        TodoListActionResult.class,
                        api.select("repositionTodoList"));
                verify(
                        client,
                        UpdateProjectFlow.class.cast(flows.get(UpdateProjectFlow.class)),
                        UpdateProjectInput.class,
                        Project.class,
                        api.select("updateProject"));
                verify(
                        client,
                        UpdateTodoListFlow.class.cast(flows.get(UpdateTodoListFlow.class)),
                        UpdateTodoListInput.class,
                        TodoList.class,
                        api.select("updateTodoList"));
                verify(
                        client,
                        UpdateMessageFlow.class.cast(flows.get(UpdateMessageFlow.class)),
                        UpdateMessageInput.class,
                        Message.class,
                        api.select("updateMessage"));
                verify(
                        client,
                        PublishMessageFlow.class.cast(flows.get(PublishMessageFlow.class)),
                        GetMessageInput.class,
                        Message.class,
                        api.select("publishMessage"));
                verify(
                        client,
                        GrantProjectAccessFlow.class.cast(flows.get(GrantProjectAccessFlow.class)),
                        ProjectPersonAccessInput.class,
                        ProjectPersonAccessResult.class,
                        api.select("grantProjectAccess"));
                verify(
                        client,
                        RevokeProjectAccessFlow.class.cast(
                                flows.get(RevokeProjectAccessFlow.class)),
                        ProjectPersonAccessInput.class,
                        ProjectPersonAccessResult.class,
                        api.select("revokeProjectAccess"));
                verify(
                        client,
                        UpdateTodoFlow.class.cast(flows.get(UpdateTodoFlow.class)),
                        UpdateTodoInput.class,
                        Todo.class,
                        api.select("updateTodo"));
                verify(
                        client,
                        UpdateScheduleEntryFlow.class.cast(
                                flows.get(UpdateScheduleEntryFlow.class)),
                        UpdateScheduleEntryInput.class,
                        ScheduleEntry.class,
                        api.select("updateScheduleEntry"));
                verify(
                        client,
                        CreateProjectFlow.class.cast(flows.get(CreateProjectFlow.class)),
                        CreateProjectInput.class,
                        Project.class,
                        api.select("createProject"));
                verify(
                        client,
                        CreateTodoListFlow.class.cast(flows.get(CreateTodoListFlow.class)),
                        CreateTodoListInput.class,
                        TodoList.class,
                        api.select("createTodoList"));
                verify(
                        client,
                        CreateTodoFlow.class.cast(flows.get(CreateTodoFlow.class)),
                        CreateTodoInput.class,
                        Todo.class,
                        api.select("createTodo"));
                verify(
                        client,
                        CreateMessageFlow.class.cast(flows.get(CreateMessageFlow.class)),
                        CreateMessageInput.class,
                        Message.class,
                        api.select("createMessage"));
                verify(
                        client,
                        CreateScheduleEntryFlow.class.cast(
                                flows.get(CreateScheduleEntryFlow.class)),
                        CreateScheduleEntryInput.class,
                        ScheduleEntry.class,
                        api.select("createScheduleEntry"));
                verify(
                        client,
                        EnrollPersonFlow.class.cast(flows.get(EnrollPersonFlow.class)),
                        EnrollPersonInput.class,
                        EnrollmentResult.class,
                        api.select("enrollPerson"));
                JsonNode projectScenario = api.select("createProject");
                api.unknownCreation = true;
                CreateProjectFlow create =
                        CreateProjectFlow.class.cast(flows.get(CreateProjectFlow.class));
                String flowId = create.getFlowType() + "-" + UUID.randomUUID();
                client.startFlow(
                        create,
                        flowId,
                        JSON.treeToValue(
                                projectScenario.required("input"), CreateProjectInput.class));
                FlowResult unconfirmed = client.waitForFlow(flowId, Duration.ofSeconds(45));
                assertEquals(FlowStatus.FAILED, unconfirmed.getStatus());
                assertTrue(
                        unconfirmed.getErrorMessage().contains("uncertain"),
                        unconfirmed.getErrorMessage());
                assertEquals(3, api.attempt.get());
            }
            serving.get(30, TimeUnit.SECONDS);
            assertEquals(54, api.requests.get());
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
        volatile JsonNode expected;
        volatile boolean unknownCreation;
        final AtomicInteger attempt = new AtomicInteger();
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
                if (!(name.startsWith("get")
                                || name.startsWith("list")
                                || ActionConnectorConformanceTest.OPERATIONS.contains(name))
                        || name.equals("listAccounts")) continue;
                if (!scenario.path("expected").path("failureKind").asText().isEmpty()
                        || scenario.path("exchanges").size() != 1) continue;
                if (scenarios.putIfAbsent(name, scenario) != null) continue;
            }
            assertEquals(40, scenarios.size());
            server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
            server.createContext("/", this::respond);
            server.start();
        }

        JsonNode select(String operation) {
            JsonNode scenario = scenarios.get(operation);
            expected = scenario.required("exchanges").get(0);
            attempt.set(0);
            return scenario;
        }

        String origin() {
            return "http://127.0.0.1:" + server.getAddress().getPort();
        }

        void respond(HttpExchange request) throws IOException {
            String path = request.getRequestURI().toASCIIString();
            JsonNode response = expected;
            requests.incrementAndGet();
            boolean valid =
                    response != null
                            && path.equals(response.required("path").asText())
                            && request.getRequestMethod()
                                    .equals(response.required("method").asText());
            if (valid) {
                java.util.Iterator<Map.Entry<String, JsonNode>> headers =
                        response.required("requestHeaders").fields();
                while (headers.hasNext()) {
                    Map.Entry<String, JsonNode> header = headers.next();
                    valid &=
                            header.getValue()
                                    .get(0)
                                    .asText()
                                    .equals(request.getRequestHeaders().getFirst(header.getKey()));
                }
                JsonNode actual = JSON.readTree(request.getRequestBody());
                valid &=
                        response.has("requestBody")
                                ? response.required("requestBody").equals(actual)
                                : actual == null || actual.isMissingNode();
            }
            if (!valid) unexpected.set(path);
            int current = attempt.incrementAndGet();
            boolean post =
                    "POST".equals(request.getRequestMethod())
                            && response.required("status").asInt() == 201;
            boolean projectCreate = post && path.endsWith("/projects.json");
            boolean injectRetry =
                    (post && current <= (projectCreate ? 4 : 1))
                            || current == 1
                                    && (requests.get() == 1
                                            || path.endsWith("/status/archived.json"));
            int status =
                    valid
                            ? (unknownCreation
                                    ? 500
                                    : injectRetry ? 503 : response.required("status").asInt())
                            : 400;
            byte[] bytes =
                    (status == 200 || status == 201)
                            ? response.path("body").asText("").getBytes(StandardCharsets.UTF_8)
                            : new byte[0];
            try {
                request.sendResponseHeaders(status, status == 204 ? -1 : bytes.length);
                if (bytes.length > 0) request.getResponseBody().write(bytes);
            } finally {
                request.close();
            }
        }

        public void close() {
            server.stop(0);
        }
    }
}
