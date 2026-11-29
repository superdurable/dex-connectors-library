// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;
import java.util.regex.Pattern;

abstract class FileQuery<I, O> implements Query<I, O> {
    private static final Pattern KEY = Pattern.compile("[A-Za-z0-9_-]{1,128}");
    private static final Pattern NODE_ID = Pattern.compile("[0-9]+:[0-9]+");
    private final FigmaClient client;
    private final String operation, success;
    private final O empty;
    private final QueryDefinition definition;

    FileQuery(FigmaClient client, String operation, String success, O empty) {
        this.client = client;
        this.operation = operation;
        this.success = success;
        this.empty = empty;
        definition = FigmaClient.definition(operation, QueryDefinition.class);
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
                switch (status) {
                    case 404:
                        return failed(
                                "notFound",
                                FailureKind.NOT_FOUND,
                                "provider resource was not found");
                    case 401:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHENTICATION,
                                "provider rejected the API key");
                    case 403:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHORIZATION,
                                "provider denied the request");
                    case 200:
                        break;
                    default:
                        return failed(
                                "providerRejected",
                                FailureKind.PROVIDER_REJECTION,
                                "provider rejected HTTP " + status);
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
                if (containsAccessToken(body, token))
                    return failed(
                            "defect",
                            FailureKind.AUTHENTICATION,
                            "provider returned the connection API key");
                try {
                    JsonNode root =
                            FigmaClient.JSON.readTree(
                                    new String(body, java.nio.charset.StandardCharsets.UTF_8));
                    if (root == null || !root.isObject())
                        throw new IOException("Missing Figma fields");
                    return QueryAttempt.branch(success, decode(root), Receipt.empty());
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "provider returned unusable JSON");
                }
            }
        } catch (FigmaClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(FailureKind.AVAILABILITY, "provider request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, empty, Receipt.empty(), new Failure(kind, "figma", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "figma", operation, message), delay);
    }

    private static String filePath(String key, String suffix) {
        if (key == null || !KEY.matcher(key).matches())
            throw new IllegalArgumentException("fileKey is invalid");
        return "/files/" + key + suffix;
    }

    static final class GetFile extends FileQuery<GetFileInput, File> {
        GetFile(FigmaClient client) {
            super(client, "getFile", "found", new File("", "", null));
        }

        String path(GetFileInput input) {
            return filePath(input == null ? null : input.fileKey, "");
        }

        File decode(JsonNode fields) throws IOException {
            return new File(name(fields), text(fields, "lastModified"), document(fields));
        }
    }

    static final class GetFileComments extends FileQuery<GetFileCommentsInput, FileComments> {
        GetFileComments(FigmaClient client) {
            super(client, "getFileComments", "listed", new FileComments(Collections.emptyList()));
        }

        String path(GetFileCommentsInput input) {
            return filePath(input == null ? null : input.fileKey, "/comments");
        }

        FileComments decode(JsonNode fields) throws IOException {
            JsonNode rows = field(fields, "comments");
            if (rows == null || !rows.isArray()) throw new IOException("Missing Figma comments");
            List<FileComment> comments = new ArrayList<>(rows.size());
            for (JsonNode row : rows) {
                if (!row.isNull() && !row.isObject())
                    throw new IOException("Invalid Figma comment");
                comments.add(new FileComment(text(row, "id"), text(row, "message")));
            }
            return new FileComments(comments);
        }
    }

    static final class GetFileNodes extends FileQuery<GetFileNodesInput, FileNodes> {
        GetFileNodes(FigmaClient client) {
            super(client, "getFileNodes", "found", new FileNodes("", "", Collections.emptyMap()));
        }

        String path(GetFileNodesInput input) {
            if (input == null
                    || input.fileKey == null
                    || !KEY.matcher(input.fileKey).matches()
                    || input.nodeIds == null
                    || input.nodeIds.isEmpty()
                    || input.nodeIds.size() > 100)
                throw new IllegalArgumentException("fileKey or nodeIds is invalid");
            for (String id : input.nodeIds)
                if (id == null || !NODE_ID.matcher(id).matches())
                    throw new IllegalArgumentException("nodeIds contains an invalid ID");
            return "/files/"
                    + input.fileKey
                    + "/nodes?ids="
                    + String.join("%2C", input.nodeIds).replace(":", "%3A");
        }

        FileNodes decode(JsonNode fields) throws IOException {
            String name = name(fields);
            JsonNode values = field(fields, "nodes");
            if (values == null || !values.isObject()) throw new IOException("Missing Figma nodes");
            Map<String, FileNode> nodes = new LinkedHashMap<>();
            Iterator<Map.Entry<String, JsonNode>> entries = values.fields();
            while (entries.hasNext()) {
                Map.Entry<String, JsonNode> entry = entries.next();
                if (!NODE_ID.matcher(entry.getKey()).matches())
                    throw new IOException("Invalid Figma node ID");
                nodes.put(entry.getKey(), new FileNode(document(entry.getValue())));
            }
            return new FileNodes(name, text(fields, "lastModified"), nodes);
        }
    }

    private static String name(JsonNode fields) throws IOException {
        String name = text(fields, "name");
        if (name.isEmpty()) throw new IOException("Missing Figma name");
        return name;
    }

    private static JsonNode document(JsonNode fields) throws IOException {
        JsonNode value = field(fields, "document");
        if (value == null || value.isNull()) throw new IOException("Missing Figma document");
        return value;
    }

    private static String text(JsonNode fields, String name) throws IOException {
        JsonNode value = field(fields, name);
        if (value == null || value.isNull()) return "";
        if (!value.isTextual()) throw new IOException("Invalid Figma text");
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
                FigmaClient.JSON.getFactory().createParser(wire)) {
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
