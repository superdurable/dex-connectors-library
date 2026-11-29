// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.MutationScenarios;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/harvest/scenarios.json",
                "https://api.harvestapp.com",
                "harvest",
                new HashSet<>(
                        Arrays.asList(
                                "listProjects",
                                "listTimeEntries",
                                "listClients",
                                "getClient",
                                "getProject",
                                "getTimeEntry",
                                "listUsers",
                                "getUser",
                                "getCurrentUser",
                                "listContacts",
                                "getContact",
                                "getCompany",
                                "listTasks",
                                "getTask",
                                "listInvoices",
                                "getInvoice",
                                "listExpenses",
                                "getExpense",
                                "listEstimates",
                                "getEstimate",
                                "updateClient",
                                "updateProject",
                                "createClient",
                                "createContact",
                                "createEstimate",
                                "createExpense",
                                "createInvoice",
                                "createProject",
                                "createTask",
                                "createTimeEntryByDuration",
                                "createTimeEntryByStartEnd",
                                "createUser",
                                "stopTimeEntry",
                                "updateTimeEntry",
                                "updateUser",
                                "updateContact",
                                "updateCompany",
                                "updateTask",
                                "updateInvoice",
                                "updateExpense",
                                "updateEstimate",
                                "deleteClient",
                                "deleteProject",
                                "deleteTimeEntry",
                                "deleteTimeEntryExternalReference",
                                "deleteUser",
                                "deleteContact",
                                "deleteTask",
                                "deleteInvoice",
                                "deleteExpense",
                                "deleteEstimate")),
                "test-secret-key",
                "",
                "");
    }

    @Override
    protected boolean replayMutation(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            java.util.function.IntSupplier attempted,
            java.util.function.IntSupplier sent)
            throws Exception {
        HarvestClient client = provider(scenario, credentials, transport);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "updateClient":
                MutationScenarios.replay(
                        client.updateClient(),
                        call,
                        HarvestClient.JSON.treeToValue(input, UpdateClientInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateProject":
                MutationScenarios.replay(
                        client.updateProject(),
                        call,
                        HarvestClient.JSON.treeToValue(input, UpdateProjectInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "stopTimeEntry":
                MutationScenarios.replay(
                        client.stopTimeEntry(),
                        call,
                        HarvestClient.JSON.treeToValue(input, TimeEntryActionInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createClient":
                MutationScenarios.replay(
                        client.createClient(),
                        call,
                        HarvestClient.JSON.treeToValue(input, CreateClientInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createContact":
                MutationScenarios.replay(
                        client.createContact(),
                        call,
                        HarvestClient.JSON.treeToValue(input, CreateContactInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createEstimate":
                MutationScenarios.replay(
                        client.createEstimate(),
                        call,
                        HarvestClient.JSON.treeToValue(input, CreateEstimateInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createExpense":
                MutationScenarios.replay(
                        client.createExpense(),
                        call,
                        HarvestClient.JSON.treeToValue(input, CreateExpenseInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createInvoice":
                MutationScenarios.replay(
                        client.createInvoice(),
                        call,
                        HarvestClient.JSON.treeToValue(input, CreateInvoiceInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createProject":
                MutationScenarios.replay(
                        client.createProject(),
                        call,
                        HarvestClient.JSON.treeToValue(input, CreateProjectInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createTask":
                MutationScenarios.replay(
                        client.createTask(),
                        call,
                        HarvestClient.JSON.treeToValue(input, CreateTaskInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createTimeEntryByDuration":
                MutationScenarios.replay(
                        client.createTimeEntryByDuration(),
                        call,
                        HarvestClient.JSON.treeToValue(input, CreateTimeEntryByDurationInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createTimeEntryByStartEnd":
                MutationScenarios.replay(
                        client.createTimeEntryByStartEnd(),
                        call,
                        HarvestClient.JSON.treeToValue(input, CreateTimeEntryByStartEndInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createUser":
                MutationScenarios.replay(
                        client.createUser(),
                        call,
                        HarvestClient.JSON.treeToValue(input, CreateUserInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateTimeEntry":
                MutationScenarios.replay(
                        client.updateTimeEntry(),
                        call,
                        HarvestClient.JSON.treeToValue(input, UpdateTimeEntryInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateUser":
                MutationScenarios.replay(
                        client.updateUser(),
                        call,
                        HarvestClient.JSON.treeToValue(input, UpdateUserInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateContact":
                MutationScenarios.replay(
                        client.updateContact(),
                        call,
                        HarvestClient.JSON.treeToValue(input, UpdateContactInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateCompany":
                MutationScenarios.replay(
                        client.updateCompany(),
                        call,
                        HarvestClient.JSON.treeToValue(input, UpdateCompanyInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateTask":
                MutationScenarios.replay(
                        client.updateTask(),
                        call,
                        HarvestClient.JSON.treeToValue(input, UpdateTaskInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateInvoice":
                MutationScenarios.replay(
                        client.updateInvoice(),
                        call,
                        HarvestClient.JSON.treeToValue(input, UpdateInvoiceInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateExpense":
                MutationScenarios.replay(
                        client.updateExpense(),
                        call,
                        HarvestClient.JSON.treeToValue(input, UpdateExpenseInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateEstimate":
                MutationScenarios.replay(
                        client.updateEstimate(),
                        call,
                        HarvestClient.JSON.treeToValue(input, UpdateEstimateInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteClient":
                MutationScenarios.replay(
                        client.deleteClient(),
                        call,
                        HarvestClient.JSON.treeToValue(input, DeleteClientInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteProject":
                MutationScenarios.replay(
                        client.deleteProject(),
                        call,
                        HarvestClient.JSON.treeToValue(input, DeleteProjectInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteTimeEntry":
                MutationScenarios.replay(
                        client.deleteTimeEntry(),
                        call,
                        HarvestClient.JSON.treeToValue(input, DeleteTimeEntryInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteTimeEntryExternalReference":
                MutationScenarios.replay(
                        client.deleteTimeEntryExternalReference(),
                        call,
                        HarvestClient.JSON.treeToValue(input, DeleteTimeEntryInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteUser":
                MutationScenarios.replay(
                        client.deleteUser(),
                        call,
                        HarvestClient.JSON.treeToValue(input, DeleteUserInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteContact":
                MutationScenarios.replay(
                        client.deleteContact(),
                        call,
                        HarvestClient.JSON.treeToValue(input, DeleteContactInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteTask":
                MutationScenarios.replay(
                        client.deleteTask(),
                        call,
                        HarvestClient.JSON.treeToValue(input, DeleteTaskInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteInvoice":
                MutationScenarios.replay(
                        client.deleteInvoice(),
                        call,
                        HarvestClient.JSON.treeToValue(input, DeleteInvoiceInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteExpense":
                MutationScenarios.replay(
                        client.deleteExpense(),
                        call,
                        HarvestClient.JSON.treeToValue(input, DeleteExpenseInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteEstimate":
                MutationScenarios.replay(
                        client.deleteEstimate(),
                        call,
                        HarvestClient.JSON.treeToValue(input, DeleteEstimateInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            default:
                return false;
        }
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        HarvestClient client = provider(scenario, credentials, transport);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "listProjects":
                return client.listProjects()
                        .invoke(
                                call,
                                HarvestClient.JSON.treeToValue(input, ListProjectsInput.class));
            case "listTimeEntries":
                return client.listTimeEntries()
                        .invoke(
                                call,
                                HarvestClient.JSON.treeToValue(input, ListTimeEntriesInput.class));
            case "listClients":
                return client.listClients()
                        .invoke(
                                call,
                                HarvestClient.JSON.treeToValue(input, ListClientsInput.class));
            case "getClient":
                return client.getClient()
                        .invoke(call, HarvestClient.JSON.treeToValue(input, GetClientInput.class));
            case "getProject":
                return client.getProject()
                        .invoke(call, HarvestClient.JSON.treeToValue(input, GetProjectInput.class));
            case "getTimeEntry":
                return client.getTimeEntry()
                        .invoke(
                                call,
                                HarvestClient.JSON.treeToValue(input, GetTimeEntryInput.class));
            case "listUsers":
                return client.listUsers()
                        .invoke(call, HarvestClient.JSON.treeToValue(input, ListUsersInput.class));
            case "getUser":
                return client.getUser()
                        .invoke(call, HarvestClient.JSON.treeToValue(input, GetUserInput.class));
            case "getCurrentUser":
                return client.getCurrentUser()
                        .invoke(
                                call,
                                HarvestClient.JSON.treeToValue(input, GetCurrentUserInput.class));
            case "listContacts":
                return client.listContacts()
                        .invoke(
                                call,
                                HarvestClient.JSON.treeToValue(input, ListContactsInput.class));
            case "getContact":
                return client.getContact()
                        .invoke(call, HarvestClient.JSON.treeToValue(input, GetContactInput.class));
            case "getCompany":
                return client.getCompany()
                        .invoke(call, HarvestClient.JSON.treeToValue(input, GetCompanyInput.class));
            case "listTasks":
                return client.listTasks()
                        .invoke(call, HarvestClient.JSON.treeToValue(input, ListTasksInput.class));
            case "getTask":
                return client.getTask()
                        .invoke(call, HarvestClient.JSON.treeToValue(input, GetTaskInput.class));
            case "listInvoices":
                return client.listInvoices()
                        .invoke(
                                call,
                                HarvestClient.JSON.treeToValue(input, ListInvoicesInput.class));
            case "getInvoice":
                return client.getInvoice()
                        .invoke(call, HarvestClient.JSON.treeToValue(input, GetInvoiceInput.class));
            case "listExpenses":
                return client.listExpenses()
                        .invoke(
                                call,
                                HarvestClient.JSON.treeToValue(input, ListExpensesInput.class));
            case "getExpense":
                return client.getExpense()
                        .invoke(call, HarvestClient.JSON.treeToValue(input, GetExpenseInput.class));
            case "listEstimates":
                return client.listEstimates()
                        .invoke(
                                call,
                                HarvestClient.JSON.treeToValue(input, ListEstimatesInput.class));
            case "getEstimate":
                return client.getEstimate()
                        .invoke(
                                call,
                                HarvestClient.JSON.treeToValue(input, GetEstimateInput.class));
            default:
                throw new AssertionError("Unexpected Harvest query");
        }
    }

    private HarvestClient provider(
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport) {
        return new HarvestClient(
                scenario.required("name").asText().endsWith("-invalid-token")
                        ? ignored -> new SecretString("")
                        : credentials,
                transport,
                "https://api.harvestapp.com",
                "123",
                scenario.required("name").asText().endsWith("-byte-limit") ? 16 : 4194304);
    }
}
