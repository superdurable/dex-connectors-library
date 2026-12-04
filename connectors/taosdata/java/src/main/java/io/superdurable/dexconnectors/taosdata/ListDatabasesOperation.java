// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.taosdata;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class ListDatabasesOperation implements Query<ListDatabasesInput, ListDatabasesOutput> {
    private static final QueryDefinition DEFINITION =
            TDengineClient.definition("listDatabases", QueryDefinition.class);
    private static final byte[] METADATA_SQL =
            "select name, ntables, status from information_schema.ins_databases;"
                    .getBytes(StandardCharsets.UTF_8);
    private static final String[] COLUMNS = {"name", "ntables", "status"};
    private final TDengineClient client;

    ListDatabasesOperation(TDengineClient client) {
        this.client = client;
    }

    public QueryDefinition definition() {
        return DEFINITION;
    }

    public QueryAttempt<ListDatabasesOutput> invoke(Call call, ListDatabasesInput input)
            throws InterruptedException {
        Credentials credentials;
        try {
            credentials = client.resolve(call);
        } catch (IOException | RuntimeException error) {
            return invalidCredentials();
        }
        if (credentials == null || credentials.cloudUrl == null || credentials.cloudToken == null)
            return invalidCredentials();
        String origin = credentials.cloudUrl.reveal(), token = credentials.cloudToken.reveal();
        if (!validCloudUrl(origin) || token == null || !token.matches("[!-~]{1,1024}"))
            return invalidCredentials();
        try {
            String escaped =
                    java.net.URLEncoder.encode(token, "UTF-8")
                            .replace("*", "%2A")
                            .replace("%7E", "~");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("POST", origin + "/rest/sql?token=" + escaped)
                            .header("Content-Type", "text/plain")
                            .body(METADATA_SQL)
                            .build();
            try (ProviderHttpResponse response = client.send(request)) {
                int status = response.getStatusCode();
                if (status == 408 || status == 429 || status >= 500)
                    return retry(
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now()));
                byte[] body = response.readBoundedBody(client.byteLimit());
                if (status != 200)
                    return fail(
                            "providerRejected",
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : FailureKind.PROVIDER_REJECTION,
                            "Metadata request rejected");
                return decode(body, origin, token);
            }
        } catch (BodyTooLargeException error) {
            return fail(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Metadata response exceeded the byte limit");
        } catch (IOException error) {
            return retry(Duration.ZERO);
        }
    }

    static boolean validCloudUrl(String origin) {
        if (origin == null || !origin.startsWith("https://")) return false;
        String host = origin.substring(8);
        if (host.length() > 253
                || !(host.endsWith(".cloud.taosdata.com") || host.endsWith(".cloud.tdengine.com")))
            return false;
        for (String label : host.split("\\.", -1))
            if (!label.matches("[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")) return false;
        return true;
    }

    private static QueryAttempt<ListDatabasesOutput> decode(
            byte[] body, String origin, String token) {
        JsonNode document;
        try {
            document = TDengineClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
        } catch (IOException error) {
            return invalidResponse();
        }
        if (document == null || !document.isObject()) return invalidResponse();
        ObjectNode fields = TDengineClient.JSON.createObjectNode();
        document.fields()
                .forEachRemaining(entry ->
                        fields.set(entry.getKey().toLowerCase(Locale.ROOT), entry.getValue()));
        JsonNode code = fields.path("code"),
                rows = fields.path("rows"),
                columns = fields.path("column_meta"),
                data = fields.path("data"),
                desc = fields.path("desc");
        if (!nullableInteger(code)
                || !nullableInteger(rows)
                || !(absent(desc) || desc.isTextual())
                || !matrix(columns)
                || !matrix(data)) return invalidResponse();
        if (code.asLong() != 0)
            return fail(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "TDengine Cloud rejected the metadata query");
        if (columns.size() != 3 || rows.asLong() != data.size()) return invalidResponse();
        for (int i = 0; i < 3; i++)
            if (!COLUMNS[i].equals(columns.path(i).path(0).textValue())) return invalidResponse();
        List<DatabaseMetadata> databases = new ArrayList<>();
        for (JsonNode row : data) {
            if (row.size() != 3 || !nullableInteger(row.get(1)) || row.get(1).asLong() < 0)
                return invalidResponse();
            String name = row.get(0).textValue(), status = row.get(2).textValue();
            if (!validText(name, 256, origin, token) || !validText(status, 64, origin, token))
                return invalidResponse();
            databases.add(new DatabaseMetadata(name, row.get(1).asLong(), status));
        }
        return QueryAttempt.branch("listed", new ListDatabasesOutput(databases), Receipt.empty());
    }

    private static boolean absent(JsonNode field) {
        return field.isMissingNode() || field.isNull();
    }

    private static boolean nullableInteger(JsonNode field) {
        return absent(field) || field.isIntegralNumber() && field.canConvertToLong();
    }

    private static boolean matrix(JsonNode field) {
        if (absent(field)) return true;
        if (!field.isArray()) return false;
        for (JsonNode row : field) if (!row.isNull() && !row.isArray()) return false;
        return true;
    }

    private static boolean validText(String value, int limit, String origin, String token) {
        return value != null
                && !value.isEmpty()
                && value.getBytes(StandardCharsets.UTF_8).length <= limit
                && !value.contains(token)
                && !value.contains(origin);
    }

    private static QueryAttempt<ListDatabasesOutput> invalidCredentials() {
        return fail(
                "defect",
                FailureKind.AUTHENTICATION,
                "Cloud credentials are unavailable or invalid");
    }

    private static QueryAttempt<ListDatabasesOutput> invalidResponse() {
        return fail("invalidResponse", FailureKind.PROTOCOL, "Invalid TDengine Cloud metadata");
    }

    private static QueryAttempt<ListDatabasesOutput> fail(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListDatabasesOutput(Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "taosdata", "listDatabases", message));
    }

    private static QueryAttempt<ListDatabasesOutput> retry(Duration delay) {
        return QueryAttempt.retry(
                new Failure(
                        FailureKind.AVAILABILITY,
                        "taosdata",
                        "listDatabases",
                        "TDengine Cloud unavailable"),
                delay);
    }
}
