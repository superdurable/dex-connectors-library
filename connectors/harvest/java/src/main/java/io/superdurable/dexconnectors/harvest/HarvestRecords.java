// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.util.*;

final class HarvestRecords {
    private HarvestRecords() {}

    private static void require(boolean valid) throws IOException {
        if (!valid) throw new IOException("Malformed Harvest provider record");
    }

    static boolean validDate(String value) {
        if (!value.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) return false;
        try {
            LocalDate.parse(value);
            return true;
        } catch (java.time.DateTimeException invalid) {
            return false;
        }
    }

    private static boolean isInvoiceState(String value) {
        return Arrays.asList("draft", "open", "paid", "closed").contains(value);
    }

    private static boolean isEstimateState(String value) {
        return Arrays.asList("draft", "sent", "accepted", "declined").contains(value);
    }

    private static String pagePath(String collection, String cursor, long perPage) {
        if (perPage < 0
                || perPage > 2000
                || (!cursor.isEmpty() && !cursor.matches("[A-Za-z0-9_-]{1,128}"))) return null;
        return "/"
                + collection
                + "?"
                + (cursor.isEmpty() ? "" : "cursor=" + cursor + "&")
                + "per_page="
                + (perPage == 0 ? 100 : perPage);
    }

    private static String nextCursor(JsonNode root, String collection) throws IOException {
        String next = text(field(field(root, "links"), "next"));
        if (next.isEmpty()) return "";
        try {
            URI uri = new URI(next);
            require(
                    "https".equalsIgnoreCase(uri.getScheme())
                            && "api.harvestapp.com".equals(uri.getRawAuthority())
                            && ("/v2/" + collection).equals(uri.getPath())
                            && (uri.getRawFragment() == null || uri.getRawFragment().isEmpty())
                            && uri.getRawQuery() != null);
            for (String pair : uri.getRawQuery().split("&")) {
                if (pair.contains(";")) continue;
                String[] parts = pair.split("=", 2);
                if (parts.length == 2 && "cursor".equals(URLDecoder.decode(parts[0], "UTF-8"))) {
                    String cursor = URLDecoder.decode(parts[1], "UTF-8");
                    require(cursor.matches("[A-Za-z0-9_-]{1,128}"));
                    return cursor;
                }
            }
        } catch (IllegalArgumentException | URISyntaxException invalid) {
            throw new IOException("Malformed Harvest pagination link", invalid);
        }
        throw new IOException("Missing Harvest cursor");
    }

    private static JsonNode field(JsonNode row, String name) throws IOException {
        if (row == null || row.isNull()) return null;
        require(row.isObject());
        JsonNode value = null;
        Iterator<Map.Entry<String, JsonNode>> entries = row.fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> entry = entries.next();
            if (name.equalsIgnoreCase(entry.getKey())) value = entry.getValue();
        }
        return value;
    }

    private static long integer(JsonNode field) throws IOException {
        if (field == null || field.isNull()) return 0;
        require(field.isIntegralNumber() && field.canConvertToLong());
        return field.longValue();
    }

    private static String text(JsonNode field) throws IOException {
        if (field == null || field.isNull()) return "";
        require(field.isTextual());
        return field.textValue();
    }

    private static double number(JsonNode field) throws IOException {
        if (field == null || field.isNull()) return 0;
        require(field.isNumber() && Double.isFinite(field.doubleValue()));
        return field.doubleValue();
    }

    private static boolean flag(JsonNode field) throws IOException {
        if (field == null || field.isNull()) return false;
        require(field.isBoolean());
        return field.booleanValue();
    }

    static String listProjectsPath(ListProjectsInput input) {
        String path = pagePath("projects", input.cursor, input.perPage);
        if (path == null) return null;
        return path;
    }

    static String listTimeEntriesPath(ListTimeEntriesInput input) {
        String path = pagePath("time_entries", input.cursor, input.perPage);
        if (path == null) return null;
        return path;
    }

    static String listClientsPath(ListClientsInput input) {
        String path = pagePath("clients", input.cursor, input.perPage);
        if (path == null) return null;
        return path;
    }

    static String listUsersPath(ListUsersInput input) {
        String path = pagePath("users", input.cursor, input.perPage);
        if (path == null) return null;
        return path;
    }

    static String listContactsPath(ListContactsInput input) {
        String path = pagePath("contacts", input.cursor, input.perPage);
        if (path == null) return null;
        if (input.clientId < 0) return null;
        if (input.clientId > 0) path += "&client_id=" + input.clientId;
        return path;
    }

    static String listTasksPath(ListTasksInput input) {
        String path = pagePath("tasks", input.cursor, input.perPage);
        if (path == null) return null;
        if (input.isActive != null) path += "&is_active=" + input.isActive;
        return path;
    }

    static String listInvoicesPath(ListInvoicesInput input) {
        String path = pagePath("invoices", input.cursor, input.perPage);
        if (path == null) return null;
        if (input.clientId < 0) return null;
        if (input.clientId > 0) path += "&client_id=" + input.clientId;
        if (!input.state.isEmpty()) {
            if (!isInvoiceState(input.state)) return null;
            path += "&state=" + input.state;
        }
        return path;
    }

    static String listExpensesPath(ListExpensesInput input) {
        String path = pagePath("expenses", input.cursor, input.perPage);
        if (path == null) return null;
        if (input.projectId < 0) return null;
        if (input.projectId > 0) path += "&project_id=" + input.projectId;
        return path;
    }

    static String listEstimatesPath(ListEstimatesInput input) {
        String path = pagePath("estimates", input.cursor, input.perPage);
        if (path == null) return null;
        if (input.clientId < 0) return null;
        if (input.clientId > 0) path += "&client_id=" + input.clientId;
        if (!input.state.isEmpty()) {
            if (!isEstimateState(input.state)) return null;
            path += "&state=" + input.state;
        }
        return path;
    }

    static CompanyRecord companyRecord(JsonNode row) throws IOException {
        CompanyRecord value =
                new CompanyRecord(
                        text(field(row, "name")),
                        text(field(row, "full_domain")),
                        flag(field(row, "is_active")),
                        flag(field(row, "wants_timestamp_timers")),
                        integer(field(row, "weekly_capacity")));
        require(
                !value.name.isEmpty()
                        && !value.fullDomain.isEmpty()
                        && value.weeklyCapacitySeconds >= 0);
        return value;
    }

    static ClientRecord clientRecord(JsonNode row) throws IOException {
        return clientRecord(row, true);
    }

    private static ClientRecord clientRecord(JsonNode row, boolean detail) throws IOException {
        ClientRecord value =
                new ClientRecord(
                        integer(field(row, "id")),
                        text(field(row, "name")),
                        flag(field(row, "is_active")),
                        text(field(row, "address")),
                        text(field(row, "currency")));
        require((!detail || (value.id > 0 && !value.name.isEmpty())));
        return value;
    }

    static ClientPage clientPage(JsonNode root) throws IOException {
        JsonNode rows = field(root, "clients");
        require(rows != null && rows.isArray());
        List<ClientRecord> values = new ArrayList<>();
        for (JsonNode row : rows) values.add(clientRecord(row, false));
        return new ClientPage(values, nextCursor(root, "clients"));
    }

    static ContactRecord contactRecord(JsonNode row) throws IOException {
        ContactRecord value =
                new ContactRecord(
                        integer(field(row, "id")),
                        integer(field(field(row, "client"), "id")),
                        text(field(row, "first_name")),
                        text(field(row, "last_name")),
                        text(field(row, "email")));
        require(
                value.id > 0
                        && value.clientId > 0
                        && !value.firstName.isEmpty()
                        && !value.lastName.isEmpty());
        return value;
    }

    static ContactPage contactPage(JsonNode root) throws IOException {
        JsonNode rows = field(root, "contacts");
        require(rows != null && rows.isArray());
        List<ContactRecord> values = new ArrayList<>();
        for (JsonNode row : rows) values.add(contactRecord(row));
        return new ContactPage(values, nextCursor(root, "contacts"));
    }

    static TaskRecord taskRecord(JsonNode row) throws IOException {
        TaskRecord value =
                new TaskRecord(
                        integer(field(row, "id")),
                        text(field(row, "name")),
                        flag(field(row, "billable_by_default")),
                        number(field(row, "default_hourly_rate")),
                        flag(field(row, "is_default")),
                        flag(field(row, "is_active")));
        require(value.id > 0 && !value.name.isEmpty() && value.defaultHourlyRate >= 0);
        return value;
    }

    static TaskPage taskPage(JsonNode root) throws IOException {
        JsonNode rows = field(root, "tasks");
        require(rows != null && rows.isArray());
        List<TaskRecord> values = new ArrayList<>();
        for (JsonNode row : rows) values.add(taskRecord(row));
        return new TaskPage(values, nextCursor(root, "tasks"));
    }

    static InvoiceRecord invoiceRecord(JsonNode row) throws IOException {
        InvoiceRecord value =
                new InvoiceRecord(
                        integer(field(row, "id")),
                        integer(field(field(row, "client"), "id")),
                        text(field(row, "number")),
                        text(field(row, "subject")),
                        text(field(row, "state")),
                        number(field(row, "amount")),
                        number(field(row, "due_amount")),
                        text(field(row, "issue_date")),
                        text(field(row, "due_date")));
        require(value.id > 0 && value.clientId > 0 && isInvoiceState(value.state));
        return value;
    }

    static InvoicePage invoicePage(JsonNode root) throws IOException {
        JsonNode rows = field(root, "invoices");
        require(rows != null && rows.isArray());
        List<InvoiceRecord> values = new ArrayList<>();
        for (JsonNode row : rows) values.add(invoiceRecord(row));
        return new InvoicePage(values, nextCursor(root, "invoices"));
    }

    static ExpenseRecord expenseRecord(JsonNode row) throws IOException {
        ExpenseRecord value =
                new ExpenseRecord(
                        integer(field(row, "id")),
                        integer(field(field(row, "project"), "id")),
                        integer(field(field(row, "expense_category"), "id")),
                        text(field(row, "notes")),
                        number(field(row, "total_cost")),
                        text(field(row, "spent_date")),
                        flag(field(row, "billable")));
        require(
                value.id > 0
                        && value.projectId > 0
                        && value.categoryId > 0
                        && validDate(value.spentDate));
        return value;
    }

    static ExpensePage expensePage(JsonNode root) throws IOException {
        JsonNode rows = field(root, "expenses");
        require(rows != null && rows.isArray());
        List<ExpenseRecord> values = new ArrayList<>();
        for (JsonNode row : rows) values.add(expenseRecord(row));
        return new ExpensePage(values, nextCursor(root, "expenses"));
    }

    static EstimateRecord estimateRecord(JsonNode row) throws IOException {
        EstimateRecord value =
                new EstimateRecord(
                        integer(field(row, "id")),
                        integer(field(field(row, "client"), "id")),
                        text(field(row, "number")),
                        text(field(row, "subject")),
                        text(field(row, "state")),
                        number(field(row, "amount")),
                        text(field(row, "issue_date")));
        require(value.id > 0 && value.clientId > 0 && isEstimateState(value.state));
        return value;
    }

    static EstimatePage estimatePage(JsonNode root) throws IOException {
        JsonNode rows = field(root, "estimates");
        require(rows != null && rows.isArray());
        List<EstimateRecord> values = new ArrayList<>();
        for (JsonNode row : rows) values.add(estimateRecord(row));
        return new EstimatePage(values, nextCursor(root, "estimates"));
    }

    static UserRecord userRecord(JsonNode row) throws IOException {
        return userRecord(row, true);
    }

    private static UserRecord userRecord(JsonNode row, boolean detail) throws IOException {
        UserRecord value =
                new UserRecord(
                        integer(field(row, "id")),
                        text(field(row, "first_name")),
                        text(field(row, "last_name")),
                        text(field(row, "email")),
                        flag(field(row, "is_active")));
        require(
                value.id > 0
                        && (!detail
                                || (!value.firstName.isEmpty()
                                        && !value.lastName.isEmpty()
                                        && !value.email.isEmpty())));
        return value;
    }

    static UserPage userPage(JsonNode root) throws IOException {
        JsonNode rows = field(root, "users");
        require(rows != null && rows.isArray());
        List<UserRecord> values = new ArrayList<>();
        for (JsonNode row : rows) values.add(userRecord(row, false));
        return new UserPage(values, nextCursor(root, "users"));
    }

    static Project project(JsonNode row) throws IOException {
        return project(row, true);
    }

    private static Project project(JsonNode row, boolean detail) throws IOException {
        Project value =
                new Project(
                        integer(field(row, "id")),
                        text(field(row, "name")),
                        flag(field(row, "is_active")));
        require((!detail || (value.id > 0 && !value.name.isEmpty())));
        return value;
    }

    static ProjectPage projectPage(JsonNode root) throws IOException {
        JsonNode rows = field(root, "projects");
        require(rows != null && rows.isArray());
        List<Project> values = new ArrayList<>();
        for (JsonNode row : rows) values.add(project(row, false));
        return new ProjectPage(values, nextCursor(root, "projects"));
    }

    static TimeEntry timeEntry(JsonNode row) throws IOException {
        return timeEntry(row, true);
    }

    private static TimeEntry timeEntry(JsonNode row, boolean detail) throws IOException {
        TimeEntry value =
                new TimeEntry(
                        integer(field(row, "id")),
                        new TimeEntryProject(integer(field(field(row, "project"), "id"))),
                        number(field(row, "hours")),
                        text(field(row, "spent_date")));
        require((!detail || (value.id > 0 && value.project.id > 0 && validDate(value.spentDate))));
        return value;
    }

    static TimeEntryPage timeEntryPage(JsonNode root) throws IOException {
        JsonNode rows = field(root, "time_entries");
        require(rows != null && rows.isArray());
        List<TimeEntry> values = new ArrayList<>();
        for (JsonNode row : rows) values.add(timeEntry(row, false));
        return new TimeEntryPage(values, nextCursor(root, "time_entries"));
    }

    static boolean isDefiniteRefusal(ProviderHttpResponse response, long limit) {
        try {
            byte[] body = response.readBoundedBody(Math.min(limit, 65536));
            JsonNode envelope =
                    HarvestClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
            if (envelope == null
                    || !envelope.isObject()
                    || envelope.size() != 1
                    || !envelope.has("error")) return false;
            JsonNode error = envelope.get("error");
            if (error.isTextual()) {
                return error.textValue()
                        .codePoints()
                        .anyMatch(code ->
                                !(Character.isSpaceChar(code)
                                        || code >= 9 && code <= 13
                                        || code == 0x85));
            }
            JsonNode code = null, status = null;
            Iterator<Map.Entry<String, JsonNode>> fields = error.fields();
            while (fields.hasNext()) {
                Map.Entry<String, JsonNode> field = fields.next();
                if (field.getKey().equalsIgnoreCase("code")) code = field.getValue();
                if (field.getKey().equalsIgnoreCase("status")) status = field.getValue();
            }
            return code != null
                    && code.isIntegralNumber()
                    && code.canConvertToInt()
                    && code.intValue() == response.getStatusCode()
                    && status != null
                    && status.isTextual()
                    && !status.textValue().isEmpty();
        } catch (IOException | BodyTooLargeException invalid) {
            return false;
        }
    }
}
