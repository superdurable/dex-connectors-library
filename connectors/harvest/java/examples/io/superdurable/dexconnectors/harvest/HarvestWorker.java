// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve Harvest queries and deletions on the named harvest connection. */
public final class HarvestWorker {
    private HarvestWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(HarvestClient.fromProject(storage.load(), "harvest"));
        }
    }

    private static void serve(HarvestClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        java.util.Arrays.<Flow<?>>asList(
                                new ListProjectsFlow(client.listProjects()),
                                new ListTimeEntriesFlow(client.listTimeEntries()),
                                new ListClientsFlow(client.listClients()),
                                new GetClientFlow(client.getClient()),
                                new GetProjectFlow(client.getProject()),
                                new GetTimeEntryFlow(client.getTimeEntry()),
                                new ListUsersFlow(client.listUsers()),
                                new GetUserFlow(client.getUser()),
                                new GetCurrentUserFlow(client.getCurrentUser()),
                                new ListContactsFlow(client.listContacts()),
                                new GetContactFlow(client.getContact()),
                                new UpdateClientFlow(client.updateClient()),
                                new UpdateProjectFlow(client.updateProject()),
                                new UpdateTimeEntryFlow(client.updateTimeEntry()),
                                new CreateClientFlow(client.createClient()),
                                new CreateContactFlow(client.createContact()),
                                new CreateEstimateFlow(client.createEstimate()),
                                new CreateExpenseFlow(client.createExpense()),
                                new CreateInvoiceFlow(client.createInvoice()),
                                new CreateProjectFlow(client.createProject()),
                                new CreateTaskFlow(client.createTask()),
                                new CreateTimeEntryByDurationFlow(
                                        client.createTimeEntryByDuration()),
                                new CreateTimeEntryByStartEndFlow(
                                        client.createTimeEntryByStartEnd()),
                                new CreateUserFlow(client.createUser()),
                                new StopTimeEntryFlow(client.stopTimeEntry()),
                                new UpdateUserFlow(client.updateUser()),
                                new UpdateContactFlow(client.updateContact()),
                                new UpdateCompanyFlow(client.updateCompany()),
                                new UpdateTaskFlow(client.updateTask()),
                                new UpdateInvoiceFlow(client.updateInvoice()),
                                new UpdateExpenseFlow(client.updateExpense()),
                                new UpdateEstimateFlow(client.updateEstimate()),
                                new DeleteClientFlow(client.deleteClient()),
                                new DeleteProjectFlow(client.deleteProject()),
                                new DeleteTimeEntryFlow(client.deleteTimeEntry()),
                                new DeleteTimeEntryExternalReferenceFlow(
                                        client.deleteTimeEntryExternalReference()),
                                new DeleteUserFlow(client.deleteUser()),
                                new DeleteContactFlow(client.deleteContact()),
                                new DeleteTaskFlow(client.deleteTask()),
                                new DeleteInvoiceFlow(client.deleteInvoice()),
                                new DeleteExpenseFlow(client.deleteExpense()),
                                new DeleteEstimateFlow(client.deleteEstimate()),
                                new GetCompanyFlow(client.getCompany()),
                                new ListTasksFlow(client.listTasks()),
                                new GetTaskFlow(client.getTask()),
                                new ListInvoicesFlow(client.listInvoices()),
                                new GetInvoiceFlow(client.getInvoice()),
                                new ListExpensesFlow(client.listExpenses()),
                                new GetExpenseFlow(client.getExpense()),
                                new ListEstimatesFlow(client.listEstimates()),
                                new GetEstimateFlow(client.getEstimate())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("harvest-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }
}
