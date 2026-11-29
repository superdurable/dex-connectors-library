// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.databind.JsonNode;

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
                                "getEstimate")),
                "test-secret-key",
                "",
                "");
    }

    @Override
    protected boolean isMutationScenario(String operation) {
        switch (operation) {
            case "createClient":
            case "createContact":
            case "createEstimate":
            case "createExpense":
            case "createInvoice":
            case "createProject":
            case "createTask":
            case "createTimeEntryByDuration":
            case "createTimeEntryByStartEnd":
            case "createUser":
            case "deleteClient":
            case "deleteContact":
            case "deleteEstimate":
            case "deleteExpense":
            case "deleteInvoice":
            case "deleteProject":
            case "deleteTask":
            case "deleteTimeEntry":
            case "deleteTimeEntryExternalReference":
            case "deleteUser":
            case "stopTimeEntry":
            case "updateClient":
            case "updateCompany":
            case "updateContact":
            case "updateEstimate":
            case "updateExpense":
            case "updateInvoice":
            case "updateProject":
            case "updateTask":
            case "updateTimeEntry":
            case "updateUser":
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
        HarvestClient client =
                new HarvestClient(
                        scenario.required("name").asText().endsWith("-invalid-token")
                                ? ignored -> new SecretString("")
                                : credentials,
                        transport,
                        "https://api.harvestapp.com",
                        "123",
                        4194304);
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
}
