// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;
import java.util.regex.Pattern;

abstract class AzureDevOpsQuery<I, O> implements Query<I, O> {
    private static final Pattern WIQL_PADDING = Pattern.compile("(?U)^\\s+|\\s+$");
    private final AzureDevOpsClient client;
    private final String operation, success;
    private final O empty;
    private final QueryDefinition definition;

    AzureDevOpsQuery(AzureDevOpsClient client, String operation, String success, O empty) {
        this.client = client;
        this.operation = operation;
        this.success = success;
        this.empty = empty;
        definition = AzureDevOpsClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    abstract String path(I input);

    byte[] requestBody(I input) throws IOException {
        return null;
    }

    abstract O decode(JsonNode fields, I input) throws IOException;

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
            try (ProviderHttpResponse response = client.send(token, path, requestBody(input))) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500) {
                    Duration delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now());
                    return status == 429
                            ? retry(
                                    FailureKind.RATE_LIMIT,
                                    "Azure DevOps rate limited the request",
                                    delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "Azure DevOps is temporarily unavailable",
                                    delay);
                }
                if (status == 404 && operation.equals("getWorkItem"))
                    return failed(
                            "notFound",
                            FailureKind.NOT_FOUND,
                            "Azure DevOps did not find the resource");
                if (status != 200)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Azure DevOps rejected HTTP " + status);
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Azure DevOps response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.TRANSPORT,
                            "Azure DevOps response was interrupted",
                            Duration.ZERO);
                }
                if (containsAccessToken(body, token)
                        || containsAccessToken(body, AzureDevOpsClient.basicPassword(token)))
                    return failed(
                            "defect",
                            FailureKind.AUTHENTICATION,
                            "Azure DevOps returned the connection credential");
                try {
                    JsonNode root =
                            AzureDevOpsClient.JSON.readTree(
                                    new String(body, java.nio.charset.StandardCharsets.UTF_8));
                    if (root == null || !root.isObject())
                        throw new IOException("Missing Azure DevOps fields");
                    return QueryAttempt.branch(success, decode(root, input), Receipt.empty());
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "Azure DevOps returned invalid JSON");
                }
            }
        } catch (AzureDevOpsClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(FailureKind.TRANSPORT, "Azure DevOps request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                empty,
                Receipt.empty(),
                new Failure(kind, "azure-devops", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "azure-devops", operation, message), delay);
    }

    static final class GetWorkItem extends AzureDevOpsQuery<GetWorkItemInput, WorkItemMetadata> {
        GetWorkItem(AzureDevOpsClient client) {
            super(client, "getWorkItem", "found", new WorkItemMetadata(0, "", "", ""));
        }

        String path(GetWorkItemInput input) {
            if (input == null
                    || input.workItemId == null
                    || !input.workItemId.matches("[0-9]+")
                    || !validWorkItemId(input.workItemId))
                throw new IllegalArgumentException(
                        "work item ID must be a positive decimal identifier");
            return "/_apis/wit/workitems/" + input.workItemId + "?api-version=7.1";
        }

        WorkItemMetadata decode(JsonNode root, GetWorkItemInput input) throws IOException {
            long id = id(root);
            JsonNode fields = field(root, "fields");
            if (fields == null || !fields.isObject())
                throw new IOException("Missing work item fields");
            return new WorkItemMetadata(
                    id,
                    requiredText(fields, "System.Title"),
                    text(fields, "System.State"),
                    text(fields, "System.WorkItemType"));
        }
    }

    static final class ListProjects extends AzureDevOpsQuery<ListProjectsInput, Projects> {
        ListProjects(AzureDevOpsClient client) {
            super(client, "listProjects", "listed", new Projects(Collections.emptyList(), 0, 0));
        }

        String path(ListProjectsInput input) {
            if (input == null || input.top < 1 || input.top > 100 || input.skip < 0)
                throw new IllegalArgumentException("project page size or offset is invalid");
            return "/_apis/projects?%24skip="
                    + input.skip
                    + "&%24top="
                    + input.top
                    + "&api-version=7.1";
        }

        Projects decode(JsonNode root, ListProjectsInput input) throws IOException {
            List<ProjectMetadata> projects = new ArrayList<>();
            for (JsonNode project : array(root, "value"))
                projects.add(
                        new ProjectMetadata(
                                requiredText(project, "id"),
                                requiredText(project, "name"),
                                text(project, "state")));
            return new Projects(projects, input.top, input.skip);
        }
    }

    static final class QueryWorkItems extends AzureDevOpsQuery<QueryWorkItemsInput, WorkItemIDs> {
        QueryWorkItems(AzureDevOpsClient client) {
            super(client, "queryWorkItems", "listed", new WorkItemIDs(Collections.emptyList()));
        }

        String path(QueryWorkItemsInput input) {
            if (input == null
                    || input.project == null
                    || input.project.isEmpty()
                    || input.project.equals(".")
                    || input.project.equals("..")
                    || utf8(input.project).length > 128
                    || input.project.chars().anyMatch(c -> "/?#\\\r\n".indexOf(c) >= 0)
                    || input.wiql == null
                    || input.top < 1
                    || input.top > 200) throw invalidQuery();
            String query = trimQuery(input.wiql);
            if (utf8(query).length > 4096 || !query.toUpperCase(Locale.ROOT).startsWith("SELECT "))
                throw invalidQuery();
            return "/"
                    + escapeProject(input.project)
                    + "/_apis/wit/wiql?%24top="
                    + input.top
                    + "&api-version=7.1";
        }

        byte[] requestBody(QueryWorkItemsInput input) throws IOException {
            return AzureDevOpsClient.JSON.writeValueAsBytes(
                    Collections.singletonMap("query", trimQuery(input.wiql)));
        }

        WorkItemIDs decode(JsonNode root, QueryWorkItemsInput input) throws IOException {
            if (!"flat".equals(text(root, "queryType")))
                throw new IOException("Expected a flat query");
            List<Long> ids = new ArrayList<>();
            for (JsonNode row : array(root, "workItems")) ids.add(id(row));
            return new WorkItemIDs(ids);
        }

        private static IllegalArgumentException invalidQuery() {
            return new IllegalArgumentException(
                    "project, WIQL SELECT query, or result limit is invalid");
        }

        private static String trimQuery(String query) {
            return WIQL_PADDING.matcher(query).replaceAll("");
        }

        private static String escapeProject(String project) {
            StringBuilder path = new StringBuilder();
            for (byte value : utf8(project)) {
                int c = value & 255;
                if (c >= 'a' && c <= 'z'
                        || c >= 'A' && c <= 'Z'
                        || c >= '0' && c <= '9'
                        || "-_.~$&+:=@".indexOf(c) >= 0) path.append((char) c);
                else
                    path.append('%')
                            .append("0123456789ABCDEF".charAt(c >> 4))
                            .append("0123456789ABCDEF".charAt(c & 15));
            }
            return path.toString();
        }

        private static byte[] utf8(String value) {
            return value.getBytes(java.nio.charset.StandardCharsets.UTF_8);
        }
    }

    private static boolean validWorkItemId(String id) {
        try {
            return Integer.parseInt(id) > 0;
        } catch (NumberFormatException invalid) {
            return false;
        }
    }

    private static long id(JsonNode fields) throws IOException {
        JsonNode value = field(fields, "id");
        if (value == null
                || !value.isIntegralNumber()
                || !value.canConvertToInt()
                || value.intValue() < 1) throw new IOException("Invalid work item ID");
        return value.longValue();
    }

    private static JsonNode array(JsonNode fields, String name) throws IOException {
        JsonNode value = field(fields, name);
        if (value == null || !value.isArray()) throw new IOException("Expected result list");
        return value;
    }

    private static String requiredText(JsonNode fields, String name) throws IOException {
        String value = text(fields, name);
        if (value.isEmpty()) throw new IOException("Missing provider field");
        return value;
    }

    private static String text(JsonNode fields, String name) throws IOException {
        JsonNode value = field(fields, name);
        if (value == null || value.isNull()) return "";
        if (!value.isTextual()) throw new IOException("Invalid Azure DevOps text");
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
                AzureDevOpsClient.JSON.getFactory().createParser(wire)) {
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
