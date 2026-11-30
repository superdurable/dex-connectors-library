// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.AccountDirectory.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.ArrayList;
import java.util.List;

/** Serves the account lookup Flow with the static basecamp connection. */
public final class AccountDirectoryWorker {
    private AccountDirectoryWorker() {}

    /** Start a Worker with the named Dex project connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            AccountDirectoryFlow flow =
                    new AccountDirectoryFlow(
                            AccountDirectory.fromProject(storage.load(), "basecamp"));
            List<Flow<?>> flows =
                    resourceFlows(ResourceQueries.fromProject(storage.load(), "basecamp"));
            flows.add(flow);
            Registry registry = new Registry(flows);
            try (BlobCache cache =
                            BlobCache.open(
                                    new BlobCacheConfig(
                                            Files.createTempDirectory("account-blobs").toString(),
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

    static List<Flow<?>> resourceFlows(ResourceQueries queries) {
        List<Flow<?>> flows = new ArrayList<>();
        flows.add(new ListProjectsFlow(queries.listProjects()));
        flows.add(new GetProjectFlow(queries.getProject()));
        flows.add(new ListTodosFlow(queries.listTodos()));
        flows.add(new GetTodoFlow(queries.getTodo()));
        flows.add(new ListPeopleFlow(queries.listPeople()));
        flows.add(new ListProjectPeopleFlow(queries.listProjectPeople()));
        flows.add(new GetPersonFlow(queries.getPerson()));
        flows.add(new ListTodoListsFlow(queries.listTodoLists()));
        flows.add(new GetTodoListFlow(queries.getTodoList()));
        flows.add(new ListMessagesFlow(queries.listMessages()));
        flows.add(new GetMessageFlow(queries.getMessage()));
        flows.add(new ListScheduleEntriesFlow(queries.listScheduleEntries()));
        flows.add(new GetScheduleEntryFlow(queries.getScheduleEntry()));
        return flows;
    }

    /** One provider query followed by completion with its account catalog. */
    public static final class AccountDirectoryFlow implements Flow<ListAccountsInput> {
        private final QueryStep<
                        ListAccountsInput, ListAccountsInput, AccountsPage, ListAccountsResult>
                query;
        private final ReturnAccounts complete = new ReturnAccounts();

        /** Bind the operation during Worker registration. */
        public AccountDirectoryFlow(ListAccountsOperation operation) {
            query =
                    new QueryStep<
                            ListAccountsInput, ListAccountsInput, AccountsPage, ListAccountsResult>(
                            AccountDirectory.newListAccountsStep(
                                            "ListAccounts",
                                            ListAccountsInput.class,
                                            new StepAnnotations(
                                                    "account-directory",
                                                    "account catalog",
                                                    "Read the available account catalog."),
                                            operation,
                                            new ConnectionRef("basecamp", "basecamp"),
                                            input -> input)
                                    .branch("listed", ReturnAccounts.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaBasecampAccountDirectory";
        }

        @Override
        public StepList<ListAccountsInput> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:account-directory group-label:"account catalog"
    // dex:explanation text:"Complete with the provider's visible account catalog."
    public static final class ReturnAccounts implements Step<ListAccountsResult> {
        @Override
        public Class<ListAccountsResult> getInputType() {
            return ListAccountsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListAccountsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
