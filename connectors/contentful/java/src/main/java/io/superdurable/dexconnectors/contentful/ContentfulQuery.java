// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;
import java.util.regex.Pattern;

abstract class ContentfulQuery<I, O> implements Query<I, O> {
    private static final Pattern ID = Pattern.compile("[A-Za-z0-9_-]+");
    private final ContentfulClient client;
    private final String operation, success;
    private final O empty;
    private final QueryDefinition definition;

    ContentfulQuery(ContentfulClient client, String operation, String success, O empty) {
        this.client = client;
        this.operation = operation;
        this.success = success;
        this.empty = empty;
        definition = ContentfulClient.definition(operation, QueryDefinition.class);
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
                if (status == 404 && success.equals("found"))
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
                            ContentfulClient.JSON.readTree(
                                    new String(body, java.nio.charset.StandardCharsets.UTF_8));
                    if (containsAccessToken(body, token))
                        return failed(
                                "defect",
                                FailureKind.AUTHENTICATION,
                                "provider returned the connection credential");
                    if (root == null || !root.isObject())
                        throw new IOException("Missing Contentful fields");
                    return QueryAttempt.branch(success, decode(root), Receipt.empty());
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "provider returned unusable JSON");
                }
            }
        } catch (ContentfulClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(FailureKind.AVAILABILITY, "provider request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                empty,
                Receipt.empty(),
                new Failure(kind, "contentful", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "contentful", operation, message), delay);
    }

    private static boolean validID(String value) {
        return value != null && ID.matcher(value).matches();
    }

    private static String pagination(long limit, long skip) {
        if (limit < 0 || limit > 1000 || skip < 0)
            throw new IllegalArgumentException("invalid pagination");
        StringJoiner query = new StringJoiner("&", "?", "").setEmptyValue("");
        if (limit > 0) query.add("limit=" + limit);
        if (skip > 0) query.add("skip=" + skip);
        return query.toString();
    }

    static final class GetEntry extends ContentfulQuery<GetEntryInput, GetEntryOutput> {
        GetEntry(ContentfulClient client) {
            super(client, "getEntry", "found", new GetEntryOutput(null));
        }

        String path(GetEntryInput input) {
            if (input == null
                    || !validID(input.spaceId)
                    || !validID(input.environmentId)
                    || !validID(input.entryId))
                throw new IllegalArgumentException("invalid resource identifier");
            return "/spaces/"
                    + input.spaceId
                    + "/environments/"
                    + input.environmentId
                    + "/entries/"
                    + input.entryId;
        }

        GetEntryOutput decode(JsonNode root) throws IOException {
            if (!root.path("sys").isObject()) throw new IOException("Incomplete provider document");
            return new GetEntryOutput(root);
        }
    }

    static final class ListEntries extends ContentfulQuery<ListEntriesInput, ListEntriesOutput> {
        ListEntries(ContentfulClient client) {
            super(client, "listEntries", "listed", new ListEntriesOutput(null));
        }

        String path(ListEntriesInput input) {
            if (input == null || !validID(input.spaceId) || !validID(input.environmentId))
                throw new IllegalArgumentException("invalid resource identifier");
            return "/spaces/"
                    + input.spaceId
                    + "/environments/"
                    + input.environmentId
                    + "/entries"
                    + pagination(input.limit, input.skip);
        }

        ListEntriesOutput decode(JsonNode root) throws IOException {
            if (!root.path("items").isArray())
                throw new IOException("Incomplete provider document");
            return new ListEntriesOutput(root);
        }
    }

    static final class GetAsset extends ContentfulQuery<GetAssetInput, ContentfulReadOutput> {
        GetAsset(ContentfulClient client) {
            super(client, "getAsset", "found", new ContentfulReadOutput(null));
        }

        String path(GetAssetInput input) {
            if (input == null
                    || !validID(input.spaceId)
                    || !validID(input.environmentId)
                    || !validID(input.assetId))
                throw new IllegalArgumentException("invalid resource identifier");
            return "/spaces/"
                    + input.spaceId
                    + "/environments/"
                    + input.environmentId
                    + "/assets/"
                    + input.assetId;
        }

        ContentfulReadOutput decode(JsonNode root) throws IOException {
            if (!root.path("sys").isObject()) throw new IOException("Incomplete provider document");
            return new ContentfulReadOutput(root);
        }
    }

    static final class ListAssets
            extends ContentfulQuery<ContentfulPageInput, ContentfulReadOutput> {
        ListAssets(ContentfulClient client) {
            super(client, "listAssets", "listed", new ContentfulReadOutput(null));
        }

        String path(ContentfulPageInput input) {
            if (input == null || !validID(input.spaceId) || !validID(input.environmentId))
                throw new IllegalArgumentException("invalid resource identifier");
            return "/spaces/"
                    + input.spaceId
                    + "/environments/"
                    + input.environmentId
                    + "/assets"
                    + pagination(input.limit, input.skip);
        }

        ContentfulReadOutput decode(JsonNode root) throws IOException {
            if (!root.path("items").isArray())
                throw new IOException("Incomplete provider document");
            return new ContentfulReadOutput(root);
        }
    }

    static final class GetContentType
            extends ContentfulQuery<GetContentTypeInput, ContentfulReadOutput> {
        GetContentType(ContentfulClient client) {
            super(client, "getContentType", "found", new ContentfulReadOutput(null));
        }

        String path(GetContentTypeInput input) {
            if (input == null
                    || !validID(input.spaceId)
                    || !validID(input.environmentId)
                    || !validID(input.contentTypeId))
                throw new IllegalArgumentException("invalid resource identifier");
            return "/spaces/"
                    + input.spaceId
                    + "/environments/"
                    + input.environmentId
                    + "/content_types/"
                    + input.contentTypeId;
        }

        ContentfulReadOutput decode(JsonNode root) throws IOException {
            if (!root.path("sys").isObject()) throw new IOException("Incomplete provider document");
            return new ContentfulReadOutput(root);
        }
    }

    static final class ListContentTypes
            extends ContentfulQuery<ContentfulPageInput, ContentfulReadOutput> {
        ListContentTypes(ContentfulClient client) {
            super(client, "listContentTypes", "listed", new ContentfulReadOutput(null));
        }

        String path(ContentfulPageInput input) {
            if (input == null || !validID(input.spaceId) || !validID(input.environmentId))
                throw new IllegalArgumentException("invalid resource identifier");
            return "/spaces/"
                    + input.spaceId
                    + "/environments/"
                    + input.environmentId
                    + "/content_types"
                    + pagination(input.limit, input.skip);
        }

        ContentfulReadOutput decode(JsonNode root) throws IOException {
            if (!root.path("items").isArray())
                throw new IOException("Incomplete provider document");
            return new ContentfulReadOutput(root);
        }
    }

    static final class GetSpace extends ContentfulQuery<GetSpaceInput, ContentfulReadOutput> {
        GetSpace(ContentfulClient client) {
            super(client, "getSpace", "found", new ContentfulReadOutput(null));
        }

        String path(GetSpaceInput input) {
            if (input == null || !validID(input.spaceId))
                throw new IllegalArgumentException("invalid resource identifier");
            return "/spaces/" + input.spaceId;
        }

        ContentfulReadOutput decode(JsonNode root) throws IOException {
            if (!root.path("sys").isObject()) throw new IOException("Incomplete provider document");
            return new ContentfulReadOutput(root);
        }
    }

    static final class ListLocales
            extends ContentfulQuery<ContentfulPageInput, ContentfulReadOutput> {
        ListLocales(ContentfulClient client) {
            super(client, "listLocales", "listed", new ContentfulReadOutput(null));
        }

        String path(ContentfulPageInput input) {
            if (input == null || !validID(input.spaceId) || !validID(input.environmentId))
                throw new IllegalArgumentException("invalid resource identifier");
            return "/spaces/"
                    + input.spaceId
                    + "/environments/"
                    + input.environmentId
                    + "/locales"
                    + pagination(input.limit, input.skip);
        }

        ContentfulReadOutput decode(JsonNode root) throws IOException {
            if (!root.path("items").isArray())
                throw new IOException("Incomplete provider document");
            return new ContentfulReadOutput(root);
        }
    }

    private static boolean containsAccessToken(byte[] body, String token) {
        String wire = new String(body, java.nio.charset.StandardCharsets.UTF_8);
        if (wire.contains(token)) return true;
        if (wire.indexOf('\\') < 0) return false;
        try (com.fasterxml.jackson.core.JsonParser fields =
                ContentfulClient.JSON.getFactory().createParser(wire)) {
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
