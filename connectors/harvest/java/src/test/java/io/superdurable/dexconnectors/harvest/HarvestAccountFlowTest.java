// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class HarvestAccountFlowTest {

    @TempDir Path directory;

    @TestFactory
    Iterable<DynamicTest> retriesAndPersistsAccountRecords() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/harvest/scenarios.json");
        JsonNode cases =
                HarvestClient.JSON.readTree(Paths.get(fixture).toFile()).required("scenarios");
        List<DynamicTest> tests = new ArrayList<>();
        for (JsonNode scenario : cases) {
            String op = scenario.path("operation").asText();
            String name =
                    op
                            + (op.equals("getClient")
                                            || op.startsWith("delete")
                                            || (op.startsWith("update")
                                                    && !op.equals("updateCompany"))
                                    ? "-wide-id"
                                    : "-success");
            String scenarioName = scenario.required("name").asText();
            boolean timerRecovery =
                    Arrays.asList(
                                    "stopTimeEntry-reconcile-after-unknown",
                                    "stopTimeEntry-readback-running")
                            .contains(scenarioName);
            if (!timerRecovery
                    && (!name.equals(scenarioName)
                            || !("GET".equals(scenario.at("/exchanges/0/method").asText())
                                    || op.startsWith("delete")
                                    || op.startsWith("create")
                                    || op.startsWith("update")))) continue;
            tests.add(DynamicTest.dynamicTest(scenarioName, () -> verify(op, scenario)));
        }
        assertEquals(52, tests.size());
        return tests;
    }

    private void verify(String operation, JsonNode scenario) throws Exception {
        boolean timer = operation.equals("stopTimeEntry");
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        HarvestClient provider =
                HarvestClient.fromProject(
                        exampleProject(),
                        "harvest",
                        request -> {
                            int index = calls.getAndIncrement();
                            JsonNode exchange =
                                    scenario.required("exchanges").required(timer ? index : 0);
                            assertEquals(exchange.required("method").asText(), request.getMethod());
                            java.net.URI url = java.net.URI.create(request.getUrl());
                            assertEquals("https", url.getScheme());
                            assertEquals("api.harvestapp.com", url.getRawAuthority());
                            assertEquals("/v2" + exchange.path("path").asText(), url.getPath());
                            Map<String, List<String>> params = new TreeMap<>();
                            if (url.getRawQuery() != null)
                                for (String pair : url.getRawQuery().split("&")) {
                                    String[] parts = pair.split("=", 2);
                                    params.computeIfAbsent(parts[0], k -> new ArrayList<>())
                                            .add(parts[1]);
                                }
                            assertEquals(
                                    exchange.path("query").isMissingNode()
                                            ? HarvestClient.JSON.createObjectNode()
                                            : exchange.path("query"),
                                    HarvestClient.JSON.valueToTree(params));
                            exchange.required("requestHeaders")
                                    .fields()
                                    .forEachRemaining(entry ->
                                            assertEquals(
                                                    entry.getValue().get(0).asText(),
                                                    request.getHeaders().get(entry.getKey())));
                            if (exchange.has("requestBody"))
                                assertTrue(
                                        exchange.required("requestBody")
                                                .equals(
                                                        (left, right) ->
                                                                left.isNumber() && right.isNumber()
                                                                        ? left.decimalValue()
                                                                                .compareTo(
                                                                                        right
                                                                                                .decimalValue())
                                                                        : left.equals(right)
                                                                                ? 0
                                                                                : 1,
                                                        HarvestClient.JSON.readTree(
                                                                request.getBody())));
                            if (!exchange.has("requestBody")) {
                                assertTrue(
                                        request.getBody() == null || request.getBody().length == 0);
                                assertNull(request.getHeaders().get("Content-Type"));
                            }
                            boolean isDelete = "DELETE".equals(request.getMethod());
                            boolean first = index == 0;
                            String reply =
                                    isDelete
                                            ? (first ? "{}" : "{\"error\":\"missing\"}")
                                            : exchange.required("body").asText();
                            return io.superdurable.dexconnectors.sdk.providerhttp
                                    .ProviderHttpResponse.buffered(
                                    timer
                                            ? exchange.required("status").asInt()
                                            : isDelete
                                                    ? (first ? 500 : 404)
                                                    : (first
                                                            ? (operation.startsWith("create")
                                                                    ? 500
                                                                    : 503)
                                                            : exchange.required("status").asInt()),
                                    null,
                                    reply.getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        });
        JsonNode input = scenario.required("input");
        JsonNode expected = scenario.at("/expected/output");
        switch (operation) {
            case "createClient":
                check(
                        new CreateClientFlow(provider.createClient()),
                        input,
                        CreateClientInput.class,
                        ClientRecord.class,
                        expected);
                break;
            case "createContact":
                check(
                        new CreateContactFlow(provider.createContact()),
                        input,
                        CreateContactInput.class,
                        ContactRecord.class,
                        expected);
                break;
            case "createEstimate":
                check(
                        new CreateEstimateFlow(provider.createEstimate()),
                        input,
                        CreateEstimateInput.class,
                        EstimateRecord.class,
                        expected);
                break;
            case "createExpense":
                check(
                        new CreateExpenseFlow(provider.createExpense()),
                        input,
                        CreateExpenseInput.class,
                        ExpenseRecord.class,
                        expected);
                break;
            case "createInvoice":
                check(
                        new CreateInvoiceFlow(provider.createInvoice()),
                        input,
                        CreateInvoiceInput.class,
                        InvoiceRecord.class,
                        expected);
                break;
            case "createProject":
                check(
                        new CreateProjectFlow(provider.createProject()),
                        input,
                        CreateProjectInput.class,
                        Project.class,
                        expected);
                break;
            case "createTask":
                check(
                        new CreateTaskFlow(provider.createTask()),
                        input,
                        CreateTaskInput.class,
                        TaskRecord.class,
                        expected);
                break;
            case "createTimeEntryByDuration":
                check(
                        new CreateTimeEntryByDurationFlow(provider.createTimeEntryByDuration()),
                        input,
                        CreateTimeEntryByDurationInput.class,
                        TimeEntry.class,
                        expected);
                break;
            case "createTimeEntryByStartEnd":
                check(
                        new CreateTimeEntryByStartEndFlow(provider.createTimeEntryByStartEnd()),
                        input,
                        CreateTimeEntryByStartEndInput.class,
                        TimeEntry.class,
                        expected);
                break;
            case "createUser":
                check(
                        new CreateUserFlow(provider.createUser()),
                        input,
                        CreateUserInput.class,
                        UserRecord.class,
                        expected);
                break;
            case "updateClient":
                check(
                        new UpdateClientFlow(provider.updateClient()),
                        input,
                        UpdateClientInput.class,
                        ClientRecord.class,
                        expected);
                break;
            case "updateProject":
                check(
                        new UpdateProjectFlow(provider.updateProject()),
                        input,
                        UpdateProjectInput.class,
                        Project.class,
                        expected);
                break;
            case "stopTimeEntry":
                check(
                        new StopTimeEntryFlow(provider.stopTimeEntry()),
                        input,
                        TimeEntryActionInput.class,
                        TimeEntry.class,
                        expected);
                break;
            case "updateTimeEntry":
                check(
                        new UpdateTimeEntryFlow(provider.updateTimeEntry()),
                        input,
                        UpdateTimeEntryInput.class,
                        TimeEntry.class,
                        expected);
                break;
            case "updateUser":
                check(
                        new UpdateUserFlow(provider.updateUser()),
                        input,
                        UpdateUserInput.class,
                        UserRecord.class,
                        expected);
                break;
            case "updateContact":
                check(
                        new UpdateContactFlow(provider.updateContact()),
                        input,
                        UpdateContactInput.class,
                        ContactRecord.class,
                        expected);
                break;
            case "updateCompany":
                check(
                        new UpdateCompanyFlow(provider.updateCompany()),
                        input,
                        UpdateCompanyInput.class,
                        CompanyRecord.class,
                        expected);
                break;
            case "updateTask":
                check(
                        new UpdateTaskFlow(provider.updateTask()),
                        input,
                        UpdateTaskInput.class,
                        TaskRecord.class,
                        expected);
                break;
            case "updateInvoice":
                check(
                        new UpdateInvoiceFlow(provider.updateInvoice()),
                        input,
                        UpdateInvoiceInput.class,
                        InvoiceRecord.class,
                        expected);
                break;
            case "updateExpense":
                check(
                        new UpdateExpenseFlow(provider.updateExpense()),
                        input,
                        UpdateExpenseInput.class,
                        ExpenseRecord.class,
                        expected);
                break;
            case "updateEstimate":
                check(
                        new UpdateEstimateFlow(provider.updateEstimate()),
                        input,
                        UpdateEstimateInput.class,
                        EstimateRecord.class,
                        expected);
                break;
            case "deleteClient":
                check(
                        new DeleteClientFlow(provider.deleteClient()),
                        input,
                        DeleteClientInput.class,
                        DeletedClient.class,
                        expected);
                break;
            case "deleteProject":
                check(
                        new DeleteProjectFlow(provider.deleteProject()),
                        input,
                        DeleteProjectInput.class,
                        DeletedProject.class,
                        expected);
                break;
            case "deleteTimeEntry":
                check(
                        new DeleteTimeEntryFlow(provider.deleteTimeEntry()),
                        input,
                        DeleteTimeEntryInput.class,
                        DeletedTimeEntry.class,
                        expected);
                break;
            case "deleteTimeEntryExternalReference":
                check(
                        new DeleteTimeEntryExternalReferenceFlow(
                                provider.deleteTimeEntryExternalReference()),
                        input,
                        DeleteTimeEntryInput.class,
                        DeletedTimeEntryExternalReference.class,
                        expected);
                break;
            case "deleteUser":
                check(
                        new DeleteUserFlow(provider.deleteUser()),
                        input,
                        DeleteUserInput.class,
                        DeletedUser.class,
                        expected);
                break;
            case "deleteContact":
                check(
                        new DeleteContactFlow(provider.deleteContact()),
                        input,
                        DeleteContactInput.class,
                        DeletedContact.class,
                        expected);
                break;
            case "deleteTask":
                check(
                        new DeleteTaskFlow(provider.deleteTask()),
                        input,
                        DeleteTaskInput.class,
                        DeletedTask.class,
                        expected);
                break;
            case "deleteInvoice":
                check(
                        new DeleteInvoiceFlow(provider.deleteInvoice()),
                        input,
                        DeleteInvoiceInput.class,
                        DeletedInvoice.class,
                        expected);
                break;
            case "deleteExpense":
                check(
                        new DeleteExpenseFlow(provider.deleteExpense()),
                        input,
                        DeleteExpenseInput.class,
                        DeletedExpense.class,
                        expected);
                break;
            case "deleteEstimate":
                check(
                        new DeleteEstimateFlow(provider.deleteEstimate()),
                        input,
                        DeleteEstimateInput.class,
                        DeletedEstimate.class,
                        expected);
                break;

            case "listProjects":
                check(
                        new ListProjectsFlow(provider.listProjects()),
                        input,
                        ListProjectsInput.class,
                        ProjectPage.class,
                        expected);
                break;
            case "listTimeEntries":
                check(
                        new ListTimeEntriesFlow(provider.listTimeEntries()),
                        input,
                        ListTimeEntriesInput.class,
                        TimeEntryPage.class,
                        expected);
                break;
            case "listClients":
                check(
                        new ListClientsFlow(provider.listClients()),
                        input,
                        ListClientsInput.class,
                        ClientPage.class,
                        expected);
                break;
            case "getClient":
                check(
                        new GetClientFlow(provider.getClient()),
                        input,
                        GetClientInput.class,
                        ClientRecord.class,
                        expected);
                break;
            case "getProject":
                check(
                        new GetProjectFlow(provider.getProject()),
                        input,
                        GetProjectInput.class,
                        Project.class,
                        expected);
                break;
            case "getTimeEntry":
                check(
                        new GetTimeEntryFlow(provider.getTimeEntry()),
                        input,
                        GetTimeEntryInput.class,
                        TimeEntry.class,
                        expected);
                break;
            case "listUsers":
                check(
                        new ListUsersFlow(provider.listUsers()),
                        input,
                        ListUsersInput.class,
                        UserPage.class,
                        expected);
                break;
            case "getUser":
                check(
                        new GetUserFlow(provider.getUser()),
                        input,
                        GetUserInput.class,
                        UserRecord.class,
                        expected);
                break;
            case "getCurrentUser":
                check(
                        new GetCurrentUserFlow(provider.getCurrentUser()),
                        input,
                        GetCurrentUserInput.class,
                        UserRecord.class,
                        expected);
                break;
            case "listContacts":
                check(
                        new ListContactsFlow(provider.listContacts()),
                        input,
                        ListContactsInput.class,
                        ContactPage.class,
                        expected);
                break;
            case "getContact":
                check(
                        new GetContactFlow(provider.getContact()),
                        input,
                        GetContactInput.class,
                        ContactRecord.class,
                        expected);
                break;
            case "getCompany":
                check(
                        new GetCompanyFlow(provider.getCompany()),
                        input,
                        GetCompanyInput.class,
                        CompanyRecord.class,
                        expected);
                break;
            case "listTasks":
                check(
                        new ListTasksFlow(provider.listTasks()),
                        input,
                        ListTasksInput.class,
                        TaskPage.class,
                        expected);
                break;
            case "getTask":
                check(
                        new GetTaskFlow(provider.getTask()),
                        input,
                        GetTaskInput.class,
                        TaskRecord.class,
                        expected);
                break;
            case "listInvoices":
                check(
                        new ListInvoicesFlow(provider.listInvoices()),
                        input,
                        ListInvoicesInput.class,
                        InvoicePage.class,
                        expected);
                break;
            case "getInvoice":
                check(
                        new GetInvoiceFlow(provider.getInvoice()),
                        input,
                        GetInvoiceInput.class,
                        InvoiceRecord.class,
                        expected);
                break;
            case "listExpenses":
                check(
                        new ListExpensesFlow(provider.listExpenses()),
                        input,
                        ListExpensesInput.class,
                        ExpensePage.class,
                        expected);
                break;
            case "getExpense":
                check(
                        new GetExpenseFlow(provider.getExpense()),
                        input,
                        GetExpenseInput.class,
                        ExpenseRecord.class,
                        expected);
                break;
            case "listEstimates":
                check(
                        new ListEstimatesFlow(provider.listEstimates()),
                        input,
                        ListEstimatesInput.class,
                        EstimatePage.class,
                        expected);
                break;
            case "getEstimate":
                check(
                        new GetEstimateFlow(provider.getEstimate()),
                        input,
                        GetEstimateInput.class,
                        EstimateRecord.class,
                        expected);
                break;
            default:
                throw new AssertionError(operation);
        }
        assertEquals(timer ? scenario.required("exchanges").size() : 2, calls.get());
    }

    private <I, O> void check(
            Flow<I> flow,
            JsonNode input,
            Class<I> inputType,
            Class<O> outputType,
            JsonNode expected)
            throws Exception {
        O result = read(flow, HarvestClient.JSON.treeToValue(input, inputType), outputType);
        JsonNode actual = HarvestClient.JSON.readTree(HarvestClient.JSON.writeValueAsBytes(result));
        assertTrue(
                expected.equals(
                        (a, b) ->
                                a.isNumber() && b.isNumber()
                                        ? a.decimalValue().compareTo(b.decimalValue())
                                        : a.equals(b) ? 0 : 1,
                        actual),
                () -> "Expected " + expected + " but received " + actual);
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
                        new FutureTask<>(() -> {
                            worker.start();
                            return null;
                        });
                new Thread(serving, "harvest-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "harvest-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }

    static LoadedProject exampleProject() throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("harvest-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_key", "test-secret-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("harvest", "harvest"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "harvest",
                        "harvest",
                        "github.com/superdurable/dex-connectors-library/connectors/harvest/go",
                        "harvest",
                        json.createObjectNode()
                                .put("accountId", "123")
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
