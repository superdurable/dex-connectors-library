// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

abstract class MetadataQueries<I, O> implements Query<I, O> {
    private final ClickHouseClient client;
    private final O empty;
    private final QueryDefinition definition;
    private final String operation, sql;

    MetadataQueries(ClickHouseClient client, String operation, String sql, O empty) {
        this.client = client;
        this.operation = operation;
        this.sql = sql;
        this.empty = empty;
        definition = ClickHouseClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    abstract String parameters(I input);

    abstract O project(List<JsonNode> rows, I input);

    @Override
    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        if (input == null)
            return failed("defect", FailureKind.VALIDATION, "Missing ClickHouse input");
        String query;
        try {
            query = "query=" + encode(sql) + parameters(input);
        } catch (IllegalArgumentException invalid) {
            return failed(
                    "defect", FailureKind.VALIDATION, "Invalid ClickHouse metadata identifier");
        }
        try (ProviderHttpResponse response = client.send(call, query)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status != 200)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "ClickHouse rejected the metadata query");
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "ClickHouse response exceeded limit");
            } catch (IOException interrupted) {
                return retry(
                        FailureKind.TRANSPORT,
                        operation.equals("listTables") ? Duration.ZERO : delay);
            }
            try {
                JsonNode payload =
                        ClickHouseClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                JsonNode data = field(payload, "data"), count = field(payload, "rows");
                if (!data.isArray()
                        || data.size() > 101
                        || !(count.isNull()
                                ? data.size() == 0
                                : count.isIntegralNumber()
                                        && count.canConvertToInt()
                                        && count.intValue() == data.size()))
                    throw new IllegalArgumentException();
                List<JsonNode> rows = new ArrayList<>(data.size());
                for (JsonNode row : data) {
                    text(row, "name");
                    rows.add(row);
                }
                return QueryAttempt.branch("listed", project(rows, input), Receipt.empty());
            } catch (IOException | IllegalArgumentException invalid) {
                return failed(
                        "invalidResponse",
                        FailureKind.PROTOCOL,
                        "Invalid ClickHouse metadata page");
            }
        } catch (ClickHouseClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "ClickHouse credentials unavailable");
        } catch (IOException transport) {
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                empty,
                Receipt.empty(),
                new Failure(kind, "clickhouse", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "clickhouse", operation, "ClickHouse request failed"), delay);
    }

    private static JsonNode field(JsonNode object, String name) {
        if (object == null || !object.isObject()) throw new IllegalArgumentException();
        JsonNode result = com.fasterxml.jackson.databind.node.NullNode.getInstance();
        Iterator<Map.Entry<String, JsonNode>> entries = object.fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> entry = entries.next();
            if (entry.getKey().equalsIgnoreCase(name)) result = entry.getValue();
        }
        return result;
    }

    private static String text(JsonNode row, String key) {
        JsonNode value = field(row, key);
        if (!value.isTextual() || value.textValue().isEmpty()) throw new IllegalArgumentException();
        return value.textValue();
    }

    private static List<String> names(List<JsonNode> rows) {
        List<String> names = new ArrayList<>();
        for (JsonNode row : rows.subList(0, Math.min(rows.size(), 100)))
            names.add(text(row, "name"));
        return names;
    }

    private static String identifier(String value) {
        if (value.isEmpty()
                || !StandardCharsets.UTF_8.newEncoder().canEncode(value)
                || value.getBytes(StandardCharsets.UTF_8).length > 128
                || value.matches("(?s)^[\\p{IsWhite_Space}].*|.*[\\p{IsWhite_Space}]$")
                || value.chars().anyMatch(c -> c < 32 || c == 127))
            throw new IllegalArgumentException();
        return encode(value);
    }

    private static String encode(String value) {
        try {
            return URLEncoder.encode(value, "UTF-8");
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
    }

    static final class ListDatabases extends MetadataQueries<ListDatabasesInput, DatabasesPage> {
        ListDatabases(ClickHouseClient client) {
            super(
                    client,
                    "listDatabases",
                    "SELECT name FROM system.databases ORDER BY name LIMIT 101 FORMAT JSON",
                    new DatabasesPage(Collections.emptyList(), false));
        }

        @Override
        String parameters(ListDatabasesInput input) {
            return "";
        }

        @Override
        DatabasesPage project(List<JsonNode> rows, ListDatabasesInput input) {
            return new DatabasesPage(names(rows), rows.size() > 100);
        }
    }

    static final class ListTables extends MetadataQueries<ListTablesInput, TablesPage> {
        ListTables(ClickHouseClient client) {
            super(
                    client,
                    "listTables",
                    "SELECT name FROM system.tables WHERE database = {database:String} ORDER BY"
                        + " name LIMIT 101 FORMAT JSON",
                    new TablesPage("", Collections.emptyList(), false));
        }

        @Override
        String parameters(ListTablesInput input) {
            return "&param_database=" + identifier(input.database);
        }

        @Override
        TablesPage project(List<JsonNode> rows, ListTablesInput input) {
            return new TablesPage(input.database, names(rows), rows.size() > 100);
        }
    }

    static final class ListColumns extends MetadataQueries<ListColumnsInput, ColumnsPage> {
        ListColumns(ClickHouseClient client) {
            super(
                    client,
                    "listColumns",
                    "SELECT name, type FROM system.columns WHERE database = {database:String} AND"
                        + " table = {table:String} ORDER BY position LIMIT 101 FORMAT JSON",
                    new ColumnsPage("", "", Collections.emptyList(), false));
        }

        @Override
        String parameters(ListColumnsInput input) {
            return "&param_database="
                    + identifier(input.database)
                    + "&param_table="
                    + identifier(input.table);
        }

        @Override
        ColumnsPage project(List<JsonNode> rows, ListColumnsInput input) {
            List<Column> columns = new ArrayList<>();
            for (JsonNode row : rows) {
                String type = text(row, "type");
                if (columns.size() < 100) columns.add(new Column(text(row, "name"), type));
            }
            return new ColumnsPage(input.database, input.table, columns, rows.size() > 100);
        }
    }
}
