// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;
import java.util.regex.Pattern;

abstract class CodaQuery<I, O> implements Query<I, O> {
    private static final Pattern ID = Pattern.compile("[A-Za-z0-9_-]+");
    private final CodaClient client;
    private final String operation, success;
    private final O empty;
    private final QueryDefinition definition;

    CodaQuery(CodaClient client, String operation, String success, O empty) {
        this.client = client;
        this.operation = operation;
        this.success = success;
        this.empty = empty;
        definition = CodaClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    abstract String path(I input);

    abstract O decode(JsonNode fields) throws IOException;

    public final QueryDefinition definition() {
        return definition;
    }

    public final QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        String path;
        try {
            path = path(input);
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, invalid.getMessage());
        }
        try {
            String token = client.resolveToken(call);
            try (ProviderHttpResponse response = client.send(token, path)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status == 409 || status >= 500) {
                    Duration delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now());
                    return status == 429
                            ? retry(FailureKind.RATE_LIMIT, "provider rate limit", delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "provider temporarily unavailable",
                                    delay);
                }
                if (status == 404 && !operation.equals("listDocs") && !operation.equals("listRows"))
                    return failed("notFound", FailureKind.NOT_FOUND, "resource was not found");
                if (status != 200) {
                    FailureKind kind;
                    switch (status) {
                        case 401:
                            kind = FailureKind.AUTHENTICATION;
                            break;
                        case 403:
                            kind = FailureKind.AUTHORIZATION;
                            break;
                        case 400:
                        case 422:
                            kind = FailureKind.VALIDATION;
                            break;
                        default:
                            kind = FailureKind.PROVIDER_REJECTION;
                    }
                    return failed(
                            "providerRejected",
                            kind,
                            "provider rejected the request with HTTP " + status);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "provider response exceeded configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "provider response was interrupted",
                            Duration.ZERO);
                }
                try {
                    JsonNode root =
                            CodaClient.JSON.readTree(
                                    new String(body, java.nio.charset.StandardCharsets.UTF_8));
                    if (containsAccessToken(body, token))
                        return failed(
                                "defect",
                                FailureKind.AUTHENTICATION,
                                "provider returned the connection credential");
                    if (root == null || !root.isObject())
                        throw new IOException("Missing Coda fields");
                    return QueryAttempt.branch(success, decode(root), Receipt.empty());
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "provider returned unusable JSON");
                }
            }
        } catch (CodaClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(FailureKind.AVAILABILITY, "provider request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, empty, Receipt.empty(), new Failure(kind, "coda", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "coda", operation, message), delay);
    }

    private static boolean validID(String value) {
        return value != null && ID.matcher(value).matches();
    }

    private static String pagination(long limit, String token, boolean metadata) {
        if (limit < 0
                || limit > 500
                || (metadata
                        && token.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 2048))
            throw new IllegalArgumentException(
                    metadata ? "limit or pageToken is invalid" : "invalid doc, table, or limit");
        StringJoiner query = new StringJoiner("&", "?", "").setEmptyValue("");
        if (limit > 0) query.add("limit=" + limit);
        if (!token.isEmpty()) {
            try {
                query.add(
                        "pageToken="
                                + java.net.URLEncoder.encode(token, "UTF-8")
                                        .replace("*", "%2A")
                                        .replace("%7E", "~"));
            } catch (java.io.UnsupportedEncodingException impossible) {
                throw new AssertionError(impossible);
            }
        }
        return query.toString();
    }

    private static <T> T identity(
            JsonNode row, java.util.function.BiFunction<String, String, T> factory)
            throws IOException {
        String id = text(row, "id"), name = text(row, "name");
        if (id.isEmpty() || name.isEmpty()) throw new IOException("Missing metadata identity");
        return factory.apply(id, name);
    }

    private static <T> List<T> items(
            JsonNode root, java.util.function.BiFunction<String, String, T> factory)
            throws IOException {
        JsonNode values = field(root, "items");
        if (values == null || !values.isArray()) throw new IOException("Missing metadata items");
        List<T> items = new ArrayList<>();
        for (JsonNode row : values) items.add(identity(row, factory));
        return items;
    }

    static final class ListDocs extends CodaQuery<ListDocsInput, DocsPage> {
        ListDocs(CodaClient client) {
            super(client, "listDocs", "listed", new DocsPage(Collections.emptyList(), ""));
        }

        String path(ListDocsInput input) {
            if (input == null) throw new IllegalArgumentException("limit or pageToken is invalid");
            return "/docs" + pagination(input.limit, input.pageToken, true);
        }

        DocsPage decode(JsonNode root) throws IOException {
            return new DocsPage(items(root, Doc::new), text(root, "nextPageToken"));
        }
    }

    static final class GetDoc extends CodaQuery<GetDocInput, Doc> {
        GetDoc(CodaClient client) {
            super(client, "getDoc", "found", new Doc("", ""));
        }

        String path(GetDocInput input) {
            if (input == null || !validID(input.docId))
                throw new IllegalArgumentException("docId is invalid");
            return "/docs/" + input.docId;
        }

        Doc decode(JsonNode root) throws IOException {
            return identity(root, Doc::new);
        }
    }

    static final class ListTables extends CodaQuery<ListTablesInput, TablesPage> {
        ListTables(CodaClient client) {
            super(client, "listTables", "listed", new TablesPage(Collections.emptyList(), ""));
        }

        String path(ListTablesInput input) {
            if (input == null || !validID(input.docId))
                throw new IllegalArgumentException("docId is invalid");
            return "/docs/"
                    + input.docId
                    + "/tables"
                    + pagination(input.limit, input.pageToken, true);
        }

        TablesPage decode(JsonNode root) throws IOException {
            return new TablesPage(items(root, Table::new), text(root, "nextPageToken"));
        }
    }

    static final class GetTable extends CodaQuery<GetTableInput, Table> {
        GetTable(CodaClient client) {
            super(client, "getTable", "found", new Table("", ""));
        }

        String path(GetTableInput input) {
            if (input == null || !validID(input.docId) || !validID(input.tableId))
                throw new IllegalArgumentException("docId or tableId is invalid");
            return "/docs/" + input.docId + "/tables/" + input.tableId;
        }

        Table decode(JsonNode root) throws IOException {
            return identity(root, Table::new);
        }
    }

    static final class ListColumns extends CodaQuery<ListColumnsInput, ColumnsPage> {
        ListColumns(CodaClient client) {
            super(client, "listColumns", "listed", new ColumnsPage(Collections.emptyList(), ""));
        }

        String path(ListColumnsInput input) {
            if (input == null || !validID(input.docId) || !validID(input.tableId))
                throw new IllegalArgumentException("docId or tableId is invalid");
            return "/docs/"
                    + input.docId
                    + "/tables/"
                    + input.tableId
                    + "/columns"
                    + pagination(input.limit, input.pageToken, true);
        }

        ColumnsPage decode(JsonNode root) throws IOException {
            return new ColumnsPage(items(root, Column::new), text(root, "nextPageToken"));
        }
    }

    static final class ListRows extends CodaQuery<ListRowsInput, ListRowsOutput> {
        ListRows(CodaClient client) {
            super(client, "listRows", "listed", new ListRowsOutput(null));
        }

        String path(ListRowsInput input) {
            if (input == null || !validID(input.docId) || !validID(input.tableId))
                throw new IllegalArgumentException("invalid doc, table, or limit");
            return "/docs/"
                    + input.docId
                    + "/tables/"
                    + input.tableId
                    + "/rows"
                    + pagination(input.limit, input.pageToken, false);
        }

        ListRowsOutput decode(JsonNode root) throws IOException {
            if (!(root.path("items").isArray())) throw new IOException("Incomplete row response");
            return new ListRowsOutput(root);
        }
    }

    static final class GetRow extends CodaQuery<GetRowInput, GetRowOutput> {
        GetRow(CodaClient client) {
            super(client, "getRow", "found", new GetRowOutput(null));
        }

        String path(GetRowInput input) {
            if (input == null
                    || !validID(input.docId)
                    || !validID(input.tableId)
                    || !validID(input.rowId))
                throw new IllegalArgumentException("doc, table, and row IDs are required");
            return "/docs/" + input.docId + "/tables/" + input.tableId + "/rows/" + input.rowId;
        }

        GetRowOutput decode(JsonNode root) throws IOException {
            if (!(root.path("id").isTextual() && !root.path("id").textValue().isEmpty()))
                throw new IOException("Incomplete row response");
            return new GetRowOutput(root);
        }
    }

    private static String text(JsonNode fields, String name) throws IOException {
        JsonNode value = field(fields, name);
        if (value == null || value.isNull()) return "";
        if (!value.isTextual()) throw new IOException("Invalid Coda text");
        return value.textValue();
    }

    private static JsonNode field(JsonNode fields, String name) {
        JsonNode value = null;
        Iterator<Map.Entry<String, JsonNode>> entries = fields.fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> entry = entries.next();
            if (entry.getKey().equalsIgnoreCase(name)) value = entry.getValue();
        }
        return value;
    }

    private static boolean containsAccessToken(byte[] body, String token) {
        String wire = new String(body, java.nio.charset.StandardCharsets.UTF_8);
        if (wire.contains(token)) return true;
        if (wire.indexOf('\\') < 0) return false;
        try (com.fasterxml.jackson.core.JsonParser fields =
                CodaClient.JSON.getFactory().createParser(wire)) {
            com.fasterxml.jackson.core.JsonToken field;
            while ((field = fields.nextToken()) != null) {
                if ((field == com.fasterxml.jackson.core.JsonToken.FIELD_NAME
                                || field == com.fasterxml.jackson.core.JsonToken.VALUE_STRING)
                        && fields.getText().contains(token)) return true;
            }
        } catch (IOException ignored) {
            // The operation classifies malformed provider JSON.
        }
        return false;
    }
}
