// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Account binding for Harvest queries, deletions and updates. */
public final class HarvestClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final long byteLimit;
    private final String baseUrl;
    private final String accountId;

    /**
     * Bind a call-time credential source and transport. A zero byte limit uses the manifest
     * default.
     */
    public HarvestClient(
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            String baseUrl,
            String accountId,
            long maxResponseBytes) {
        this.baseUrl =
                ProviderHttp.validateBaseUrl(
                        baseUrl == null || baseUrl.isEmpty()
                                ? "https://api.harvestapp.com/v2"
                                : baseUrl);
        if (accountId == null || !accountId.matches("[1-9][0-9]{0,18}"))
            throw new IllegalArgumentException("Invalid Harvest account ID");
        this.accountId = accountId;
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes < 0) throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes == 0 ? 4194304 : maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static HarvestClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static HarvestClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static HarvestClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "harvest".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Harvest connection is missing"));
        if (!"harvest".equals(selected.getProvider()))
            throw new IllegalArgumentException("Harvest connection provider differs");
        String accountId = "";
        String baseUrl = "https://api.harvestapp.com/v2";
        long timeout = 30000000000L;
        long limit = 4194304;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "accountId":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Harvest account ID");
                    accountId = value.textValue();
                    break;
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Harvest base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Harvest timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Harvest response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Harvest configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("harvest", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("api_key").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new SecretString(material.get("api_key").textValue());
                        },
                        null);
        return new HarvestClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout),
                                baseUrl.startsWith("http://")
                                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                        : AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                baseUrl,
                accountId,
                limit);
    }

    /** Bind the listProjects query to this Harvest account. */
    public Query<ListProjectsInput, ProjectPage> listProjects() {
        return new HarvestQuery<>(
                this,
                "listProjects",
                HarvestRecords::listProjectsPath,
                HarvestRecords::projectPage,
                new ProjectPage(null, ""),
                "listed",
                false);
    }

    /** Bind the listTimeEntries query to this Harvest account. */
    public Query<ListTimeEntriesInput, TimeEntryPage> listTimeEntries() {
        return new HarvestQuery<>(
                this,
                "listTimeEntries",
                HarvestRecords::listTimeEntriesPath,
                HarvestRecords::timeEntryPage,
                new TimeEntryPage(null, ""),
                "listed",
                false);
    }

    /** Bind the listClients query to this Harvest account. */
    public Query<ListClientsInput, ClientPage> listClients() {
        return new HarvestQuery<>(
                this,
                "listClients",
                HarvestRecords::listClientsPath,
                HarvestRecords::clientPage,
                new ClientPage(null, ""),
                "listed",
                false);
    }

    /** Bind the getClient query to this Harvest account. */
    public Query<GetClientInput, ClientRecord> getClient() {
        return new HarvestQuery<>(
                this,
                "getClient",
                input -> input.id > 0 ? "/clients/" + input.id : null,
                HarvestRecords::clientRecord,
                new ClientRecord(0, "", false, "", ""),
                "found",
                true);
    }

    /** Bind the getProject query to this Harvest account. */
    public Query<GetProjectInput, Project> getProject() {
        return new HarvestQuery<>(
                this,
                "getProject",
                input -> input.id > 0 ? "/projects/" + input.id : null,
                HarvestRecords::project,
                new Project(0, "", false),
                "found",
                true);
    }

    /** Bind the getTimeEntry query to this Harvest account. */
    public Query<GetTimeEntryInput, TimeEntry> getTimeEntry() {
        return new HarvestQuery<>(
                this,
                "getTimeEntry",
                input -> input.id > 0 ? "/time_entries/" + input.id : null,
                HarvestRecords::timeEntry,
                new TimeEntry(0, null, 0, ""),
                "found",
                true);
    }

    /** Bind the listUsers query to this Harvest account. */
    public Query<ListUsersInput, UserPage> listUsers() {
        return new HarvestQuery<>(
                this,
                "listUsers",
                HarvestRecords::listUsersPath,
                HarvestRecords::userPage,
                new UserPage(null, ""),
                "listed",
                false);
    }

    /** Bind the getUser query to this Harvest account. */
    public Query<GetUserInput, UserRecord> getUser() {
        return new HarvestQuery<>(
                this,
                "getUser",
                input -> input.id > 0 ? "/users/" + input.id : null,
                HarvestRecords::userRecord,
                new UserRecord(0, "", "", "", false),
                "found",
                true);
    }

    /** Bind the getCurrentUser query to this Harvest account. */
    public Query<GetCurrentUserInput, UserRecord> getCurrentUser() {
        return new HarvestQuery<>(
                this,
                "getCurrentUser",
                input -> "/users/me",
                HarvestRecords::userRecord,
                new UserRecord(0, "", "", "", false),
                "found",
                false);
    }

    /** Bind the listContacts query to this Harvest account. */
    public Query<ListContactsInput, ContactPage> listContacts() {
        return new HarvestQuery<>(
                this,
                "listContacts",
                HarvestRecords::listContactsPath,
                HarvestRecords::contactPage,
                new ContactPage(null, ""),
                "listed",
                false);
    }

    /** Bind the getContact query to this Harvest account. */
    public Query<GetContactInput, ContactRecord> getContact() {
        return new HarvestQuery<>(
                this,
                "getContact",
                input -> input.id > 0 ? "/contacts/" + input.id : null,
                HarvestRecords::contactRecord,
                new ContactRecord(0, 0, "", "", ""),
                "found",
                true);
    }

    /** Bind the getCompany query to this Harvest account. */
    public Query<GetCompanyInput, CompanyRecord> getCompany() {
        return new HarvestQuery<>(
                this,
                "getCompany",
                input -> "/company",
                HarvestRecords::companyRecord,
                new CompanyRecord("", "", false, false, 0),
                "found",
                false);
    }

    /** Bind the listTasks query to this Harvest account. */
    public Query<ListTasksInput, TaskPage> listTasks() {
        return new HarvestQuery<>(
                this,
                "listTasks",
                HarvestRecords::listTasksPath,
                HarvestRecords::taskPage,
                new TaskPage(null, ""),
                "listed",
                false);
    }

    /** Bind the getTask query to this Harvest account. */
    public Query<GetTaskInput, TaskRecord> getTask() {
        return new HarvestQuery<>(
                this,
                "getTask",
                input -> input.id > 0 ? "/tasks/" + input.id : null,
                HarvestRecords::taskRecord,
                new TaskRecord(0, "", false, 0, false, false),
                "found",
                true);
    }

    /** Bind the listInvoices query to this Harvest account. */
    public Query<ListInvoicesInput, InvoicePage> listInvoices() {
        return new HarvestQuery<>(
                this,
                "listInvoices",
                HarvestRecords::listInvoicesPath,
                HarvestRecords::invoicePage,
                new InvoicePage(null, ""),
                "listed",
                false);
    }

    /** Bind the getInvoice query to this Harvest account. */
    public Query<GetInvoiceInput, InvoiceRecord> getInvoice() {
        return new HarvestQuery<>(
                this,
                "getInvoice",
                input -> input.id > 0 ? "/invoices/" + input.id : null,
                HarvestRecords::invoiceRecord,
                new InvoiceRecord(0, 0, "", "", "", 0, 0, "", ""),
                "found",
                true);
    }

    /** Bind the listExpenses query to this Harvest account. */
    public Query<ListExpensesInput, ExpensePage> listExpenses() {
        return new HarvestQuery<>(
                this,
                "listExpenses",
                HarvestRecords::listExpensesPath,
                HarvestRecords::expensePage,
                new ExpensePage(null, ""),
                "listed",
                false);
    }

    /** Bind the getExpense query to this Harvest account. */
    public Query<GetExpenseInput, ExpenseRecord> getExpense() {
        return new HarvestQuery<>(
                this,
                "getExpense",
                input -> input.id > 0 ? "/expenses/" + input.id : null,
                HarvestRecords::expenseRecord,
                new ExpenseRecord(0, 0, 0, "", 0, "", false),
                "found",
                true);
    }

    /** Bind the listEstimates query to this Harvest account. */
    public Query<ListEstimatesInput, EstimatePage> listEstimates() {
        return new HarvestQuery<>(
                this,
                "listEstimates",
                HarvestRecords::listEstimatesPath,
                HarvestRecords::estimatePage,
                new EstimatePage(null, ""),
                "listed",
                false);
    }

    /** Bind the getEstimate query to this Harvest account. */
    public Query<GetEstimateInput, EstimateRecord> getEstimate() {
        return new HarvestQuery<>(
                this,
                "getEstimate",
                input -> input.id > 0 ? "/estimates/" + input.id : null,
                HarvestRecords::estimateRecord,
                new EstimateRecord(0, 0, "", "", "", 0, ""),
                "found",
                true);
    }

    /** Delete a Harvest client by ID. */
    public Mutation<DeleteClientInput, DeletedClient> deleteClient() {
        return new HarvestDeletion<>(
                this, "deleteClient", "/clients", "", input -> input.id, DeletedClient::new);
    }

    /** Delete a Harvest project by ID. */
    public Mutation<DeleteProjectInput, DeletedProject> deleteProject() {
        return new HarvestDeletion<>(
                this, "deleteProject", "/projects", "", input -> input.id, DeletedProject::new);
    }

    /** Delete a Harvest time entry by ID. */
    public Mutation<DeleteTimeEntryInput, DeletedTimeEntry> deleteTimeEntry() {
        return new HarvestDeletion<>(
                this,
                "deleteTimeEntry",
                "/time_entries",
                "",
                input -> input.id,
                DeletedTimeEntry::new);
    }

    /** Delete a Harvest time entry external reference by ID. */
    public Mutation<DeleteTimeEntryInput, DeletedTimeEntryExternalReference>
            deleteTimeEntryExternalReference() {
        return new HarvestDeletion<>(
                this,
                "deleteTimeEntryExternalReference",
                "/time_entries",
                "/external_reference",
                input -> input.id,
                DeletedTimeEntryExternalReference::new);
    }

    /** Delete a Harvest user by ID. */
    public Mutation<DeleteUserInput, DeletedUser> deleteUser() {
        return new HarvestDeletion<>(
                this, "deleteUser", "/users", "", input -> input.id, DeletedUser::new);
    }

    /** Delete a Harvest contact by ID. */
    public Mutation<DeleteContactInput, DeletedContact> deleteContact() {
        return new HarvestDeletion<>(
                this, "deleteContact", "/contacts", "", input -> input.id, DeletedContact::new);
    }

    /** Delete a Harvest task by ID. */
    public Mutation<DeleteTaskInput, DeletedTask> deleteTask() {
        return new HarvestDeletion<>(
                this, "deleteTask", "/tasks", "", input -> input.id, DeletedTask::new);
    }

    /** Delete a Harvest invoice by ID. */
    public Mutation<DeleteInvoiceInput, DeletedInvoice> deleteInvoice() {
        return new HarvestDeletion<>(
                this, "deleteInvoice", "/invoices", "", input -> input.id, DeletedInvoice::new);
    }

    /** Delete a Harvest expense by ID. */
    public Mutation<DeleteExpenseInput, DeletedExpense> deleteExpense() {
        return new HarvestDeletion<>(
                this, "deleteExpense", "/expenses", "", input -> input.id, DeletedExpense::new);
    }

    /** Delete a Harvest estimate by ID. */
    public Mutation<DeleteEstimateInput, DeletedEstimate> deleteEstimate() {
        return new HarvestDeletion<>(
                this, "deleteEstimate", "/estimates", "", input -> input.id, DeletedEstimate::new);
    }

    /** Apply supplied fields to the selected Harvest client. */
    public Mutation<UpdateClientInput, ClientRecord> updateClient() {
        return new HarvestUpdate<>(
                this,
                "updateClient",
                "/clients",
                HarvestRecords::clientRecord,
                new ClientRecord(0, "", false, "", ""));
    }

    /** Apply supplied fields to the selected Harvest project. */
    public Mutation<UpdateProjectInput, Project> updateProject() {
        return new HarvestUpdate<>(
                this,
                "updateProject",
                "/projects",
                HarvestRecords::project,
                new Project(0, "", false));
    }

    /** Create a Harvest client within the Step send budget. */
    public Mutation<CreateClientInput, ClientRecord> createClient() {
        return new HarvestCreation<>(
                this,
                "createClient",
                "/clients",
                HarvestRecords::clientRecord,
                new ClientRecord(0, "", false, "", ""),
                record -> record.id);
    }

    /** Create a Harvest contact within the Step send budget. */
    public Mutation<CreateContactInput, ContactRecord> createContact() {
        return new HarvestCreation<>(
                this,
                "createContact",
                "/contacts",
                HarvestRecords::contactRecord,
                new ContactRecord(0, 0, "", "", ""),
                record -> record.id);
    }

    /** Create a Harvest estimate within the Step send budget. */
    public Mutation<CreateEstimateInput, EstimateRecord> createEstimate() {
        return new HarvestCreation<>(
                this,
                "createEstimate",
                "/estimates",
                HarvestRecords::estimateRecord,
                new EstimateRecord(0, 0, "", "", "", 0, ""),
                record -> record.id);
    }

    /** Create a Harvest expense within the Step send budget. */
    public Mutation<CreateExpenseInput, ExpenseRecord> createExpense() {
        return new HarvestCreation<>(
                this,
                "createExpense",
                "/expenses",
                HarvestRecords::expenseRecord,
                new ExpenseRecord(0, 0, 0, "", 0, "", false),
                record -> record.id);
    }

    /** Create a Harvest invoice within the Step send budget. */
    public Mutation<CreateInvoiceInput, InvoiceRecord> createInvoice() {
        return new HarvestCreation<>(
                this,
                "createInvoice",
                "/invoices",
                HarvestRecords::invoiceRecord,
                new InvoiceRecord(0, 0, "", "", "", 0, 0, "", ""),
                record -> record.id);
    }

    /** Create a Harvest project within the Step send budget. */
    public Mutation<CreateProjectInput, Project> createProject() {
        return new HarvestCreation<>(
                this,
                "createProject",
                "/projects",
                HarvestRecords::project,
                new Project(0, "", false),
                record -> record.id);
    }

    /** Create a Harvest task within the Step send budget. */
    public Mutation<CreateTaskInput, TaskRecord> createTask() {
        return new HarvestCreation<>(
                this,
                "createTask",
                "/tasks",
                HarvestRecords::taskRecord,
                new TaskRecord(0, "", false, 0, false, false),
                record -> record.id);
    }

    /** Create a Harvest time entry within the Step send budget. */
    public Mutation<CreateTimeEntryByDurationInput, TimeEntry> createTimeEntryByDuration() {
        return new HarvestCreation<>(
                this,
                "createTimeEntryByDuration",
                "/time_entries",
                HarvestRecords::timeEntry,
                new TimeEntry(0, null, 0, ""),
                record -> record.id);
    }

    /** Create a Harvest time entry within the Step send budget. */
    public Mutation<CreateTimeEntryByStartEndInput, TimeEntry> createTimeEntryByStartEnd() {
        return new HarvestCreation<>(
                this,
                "createTimeEntryByStartEnd",
                "/time_entries",
                HarvestRecords::timeEntry,
                new TimeEntry(0, null, 0, ""),
                record -> record.id);
    }

    /** Create a Harvest user within the Step send budget. */
    public Mutation<CreateUserInput, UserRecord> createUser() {
        return new HarvestCreation<>(
                this,
                "createUser",
                "/users",
                HarvestRecords::userRecord,
                new UserRecord(0, "", "", "", false),
                record -> record.id);
    }

    /** Stop a Harvest timer and confirm its state before repeating the stop request. */
    public Mutation<TimeEntryActionInput, TimeEntry> stopTimeEntry() {
        return new HarvestTimerStop(this);
    }

    /** Apply supplied fields to the selected Harvest time entry. */
    public Mutation<UpdateTimeEntryInput, TimeEntry> updateTimeEntry() {
        return new HarvestUpdate<>(
                this,
                "updateTimeEntry",
                "/time_entries",
                HarvestRecords::timeEntry,
                new TimeEntry(0, null, 0, ""));
    }

    /** Apply supplied fields to the selected Harvest user. */
    public Mutation<UpdateUserInput, UserRecord> updateUser() {
        return new HarvestUpdate<>(
                this,
                "updateUser",
                "/users",
                HarvestRecords::userRecord,
                new UserRecord(0, "", "", "", false));
    }

    /** Apply supplied fields to the selected Harvest contact. */
    public Mutation<UpdateContactInput, ContactRecord> updateContact() {
        return new HarvestUpdate<>(
                this,
                "updateContact",
                "/contacts",
                HarvestRecords::contactRecord,
                new ContactRecord(0, 0, "", "", ""));
    }

    /** Apply supplied fields to the selected Harvest company. */
    public Mutation<UpdateCompanyInput, CompanyRecord> updateCompany() {
        return new HarvestUpdate<>(
                this,
                "updateCompany",
                "/company",
                HarvestRecords::companyRecord,
                new CompanyRecord("", "", false, false, 0));
    }

    /** Apply supplied fields to the selected Harvest task. */
    public Mutation<UpdateTaskInput, TaskRecord> updateTask() {
        return new HarvestUpdate<>(
                this,
                "updateTask",
                "/tasks",
                HarvestRecords::taskRecord,
                new TaskRecord(0, "", false, 0, false, false));
    }

    /** Apply supplied fields to the selected Harvest invoice. */
    public Mutation<UpdateInvoiceInput, InvoiceRecord> updateInvoice() {
        return new HarvestUpdate<>(
                this,
                "updateInvoice",
                "/invoices",
                HarvestRecords::invoiceRecord,
                new InvoiceRecord(0, 0, "", "", "", 0, 0, "", ""));
    }

    /** Apply supplied fields to the selected Harvest expense. */
    public Mutation<UpdateExpenseInput, ExpenseRecord> updateExpense() {
        return new HarvestUpdate<>(
                this,
                "updateExpense",
                "/expenses",
                HarvestRecords::expenseRecord,
                new ExpenseRecord(0, 0, 0, "", 0, "", false));
    }

    /** Apply supplied fields to the selected Harvest estimate. */
    public Mutation<UpdateEstimateInput, EstimateRecord> updateEstimate() {
        return new HarvestUpdate<>(
                this,
                "updateEstimate",
                "/estimates",
                HarvestRecords::estimateRecord,
                new EstimateRecord(0, 0, "", "", "", 0, ""));
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Harvest operation definition", error);
        }
    }

    SecretString resolveCredentials(Call call) throws IOException, InterruptedException {
        SecretString resolved;
        try {
            resolved = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (resolved == null || !ProviderHttp.isHeaderSafeCredential(resolved.reveal()))
            throw new CredentialFailure();
        return resolved;
    }

    ProviderHttpResponse send(String method, SecretString credentials, String path)
            throws IOException, InterruptedException {
        return send(method, credentials, path, null);
    }

    ProviderHttpResponse send(String method, SecretString credentials, String path, byte[] body)
            throws IOException, InterruptedException {
        String url = baseUrl + path;
        String authorization = "Bearer " + credentials.reveal();
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder(method, url)
                        .header("Accept", "application/json")
                        .header("Authorization", authorization)
                        .header("Harvest-Account-Id", accountId)
                        .header("User-Agent", "superdurable-harvest-connector");
        if (body != null) request.header("Content-Type", "application/json").body(body);
        return transport.send(request.build());
    }

    static final class CredentialFailure extends IOException {
        CredentialFailure() {
            super("Harvest API key is unavailable or invalid");
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                HarvestClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/harvest/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Harvest resource", e);
        }
    }
}
