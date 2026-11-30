// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tiankechat;

import com.fasterxml.jackson.core.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class ListKnowledgeEntriesQuery
        implements Query<ListKnowledgeEntriesInput, ListKnowledgeEntriesOutput> {
    private final TiankeChatClient client;
    private final Clock clock;
    private final java.util.function.Consumer<byte[]> random;
    private static final ListKnowledgeEntriesOutput EMPTY =
            new ListKnowledgeEntriesOutput(Collections.emptyList(), 0, 0, 0);
    private final QueryDefinition definition =
            TiankeChatClient.definition("listKnowledgeEntries", QueryDefinition.class);

    ListKnowledgeEntriesQuery(
            TiankeChatClient client, Clock clock, java.util.function.Consumer<byte[]> random) {
        this.clock = clock;
        this.random = Objects.requireNonNull(random);
        this.client = client;
        definition.validate();
    }

    public final QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<ListKnowledgeEntriesOutput> invoke(
            Call call, ListKnowledgeEntriesInput input) throws InterruptedException {
        try {
            TiankeChatClient.Credentials credentials = client.resolveCredentials(call);
            long page = input.page == 0 ? 1 : input.page;
            long limit = input.limit == 0 ? 20 : input.limit;
            if (page < 1 || page > 1000000 || limit < 1 || limit > 100)
                return failed("defect", FailureKind.VALIDATION, "Invalid knowledge page or limit");
            String path = "/api/openapi/knowledge?limit=" + limit + "&page=" + page;
            byte[] nonce = new byte[16];
            try {
                random.accept(nonce);
            } catch (RuntimeException unavailable) {
                return retry(
                        FailureKind.AVAILABILITY, "request nonce is unavailable", Duration.ZERO);
            }
            try (ProviderHttpResponse response =
                    client.send(
                            credentials,
                            TiankeChatClient.hex(nonce),
                            clock.instant().getEpochSecond(),
                            path)) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), clock.instant());
                if (status == 429 || status == 408 || status >= 500) {
                    return status == 429
                            ? retry(
                                    FailureKind.RATE_LIMIT,
                                    "TiankeChat rate limited the request",
                                    delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "TiankeChat application API is temporarily unavailable",
                                    delay);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "TiankeChat response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "TiankeChat response was interrupted",
                            Duration.ZERO);
                }
                if (status != 200) {
                    FailureKind kind;
                    switch (status) {
                        case 401:
                            kind = FailureKind.AUTHENTICATION;
                            break;
                        case 403:
                            kind = FailureKind.AUTHORIZATION;
                            break;
                        default:
                            kind = FailureKind.PROVIDER_REJECTION;
                    }
                    return failed(
                            "providerRejected",
                            kind,
                            "TiankeChat rejected application query with HTTP " + status);
                }
                try {
                    return decode(body, limit);
                } catch (IOException | IllegalArgumentException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "TiankeChat returned invalid application data");
                }
            }
        } catch (TiankeChatClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(
                    FailureKind.AVAILABILITY, "TiankeChat application query failed", Duration.ZERO);
        }
    }

    private QueryAttempt<ListKnowledgeEntriesOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "tiankechat", "listKnowledgeEntries", message));
    }

    private QueryAttempt<ListKnowledgeEntriesOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "tiankechat", "listKnowledgeEntries", message), delay);
    }

    private QueryAttempt<ListKnowledgeEntriesOutput> decode(byte[] body, long requestedLimit)
            throws IOException {
        PageWire wire = new PageWire();
        try (JsonParser parser =
                TiankeChatClient.JSON
                        .getFactory()
                        .createParser(new String(body, java.nio.charset.StandardCharsets.UTF_8))) {
            if (parser.nextToken() != JsonToken.START_OBJECT)
                throw new IOException("Invalid knowledge page");
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String name = parser.currentName().toLowerCase(Locale.ROOT);
                JsonToken token = parser.nextToken();
                switch (name) {
                    case "ok":
                        wire.ok = bool(parser);
                        break;
                    case "total":
                        wire.total = integer(parser);
                        break;
                    case "page":
                        wire.page = integer(parser);
                        break;
                    case "limit":
                        wire.limit = integer(parser);
                        break;
                    case "items":
                        wire.items = token == JsonToken.VALUE_NULL ? null : readEntries(parser);
                        break;
                    default:
                        parser.skipChildren();
                }
            }
            if (parser.currentToken() != JsonToken.END_OBJECT
                    || parser.nextToken() != null
                    || wire.ok == null) throw new IOException("Invalid knowledge page");
        }
        if (!wire.ok)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "TiankeChat rejected the knowledge request");
        if (wire.total == null
                || wire.total < 0
                || wire.page == null
                || wire.page < 1
                || wire.limit == null
                || wire.limit < 1
                || wire.items == null
                || wire.items.size() > requestedLimit)
            throw new IOException("Invalid knowledge pagination");
        List<ListKnowledgeEntriesOutput.KnowledgeEntry> entries = new ArrayList<>();
        for (EntryWire item : wire.items) {
            if (item.id == null
                    || item.id <= 0
                    || item.active == null
                    || item.hits == null
                    || item.hits < 0
                    || item.category.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 256)
                throw new IOException("Invalid knowledge entry");
            entries.add(
                    new ListKnowledgeEntriesOutput.KnowledgeEntry(
                            item.id, item.category, item.active, item.hits));
        }
        return QueryAttempt.branch(
                "listed",
                new ListKnowledgeEntriesOutput(entries, wire.total, wire.page, wire.limit),
                Receipt.empty(),
                null);
    }

    private static List<EntryWire> readEntries(JsonParser parser) throws IOException {
        if (parser.currentToken() != JsonToken.START_ARRAY)
            throw new IOException("Expected knowledge entries");
        List<EntryWire> items = new ArrayList<>();
        while (parser.nextToken() != JsonToken.END_ARRAY) {
            EntryWire item = new EntryWire();
            items.add(item);
            if (parser.currentToken() == JsonToken.VALUE_NULL) continue;
            if (parser.currentToken() != JsonToken.START_OBJECT)
                throw new IOException("Expected knowledge entry");
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String name = parser.currentName().toLowerCase(Locale.ROOT);
                JsonToken token = parser.nextToken();
                switch (name) {
                    case "id":
                        item.id = integer(parser);
                        break;
                    case "active":
                        item.active = bool(parser);
                        break;
                    case "hit_count":
                        item.hits = integer(parser);
                        break;
                    case "category":
                        if (token == JsonToken.VALUE_STRING) item.category = parser.getText();
                        else if (token != JsonToken.VALUE_NULL)
                            throw new IOException("Invalid category");
                        break;
                    default:
                        parser.skipChildren();
                }
            }
            if (parser.currentToken() != JsonToken.END_OBJECT)
                throw new IOException("Invalid entry");
        }
        return items;
    }

    private static Boolean bool(JsonParser parser) throws IOException {
        if (parser.currentToken() == JsonToken.VALUE_NULL) return null;
        return parser.getBooleanValue();
    }

    private static Long integer(JsonParser parser) throws IOException {
        if (parser.currentToken() == JsonToken.VALUE_NULL) return null;
        if (parser.currentToken() != JsonToken.VALUE_NUMBER_INT)
            throw new IOException("Expected integer");
        return parser.getLongValue();
    }

    private static final class PageWire {
        Boolean ok;
        Long total, page, limit;
        List<EntryWire> items;
    }

    private static final class EntryWire {
        Long id, hits;
        Boolean active;
        String category = "";
    }
}
