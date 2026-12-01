// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressRefusalException;
import io.superdurable.dexconnectors.sdk.providerhttp.BodyTooLargeException;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderTransportException;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

abstract class MiroQuery<Input, Output> implements Query<Input, Output> {
    private static final String PATH_SAFE = "-._~$&+:=@";
    private static final char[] HEX = "0123456789ABCDEF".toCharArray();
    private final MiroClient client;
    private final String operation;
    private final String success;
    private final boolean hasNotFound;
    private final Output empty;
    private final QueryDefinition definition;

    MiroQuery(MiroClient client, String operation, String success, boolean hasNotFound, Output empty) {
        this.client = client;
        this.operation = operation;
        this.success = success;
        this.hasNotFound = hasNotFound;
        this.empty = empty;
        this.definition = MiroClient.definition(operation, QueryDefinition.class);
        this.definition.validate();
    }

    abstract String path(Input input);

    abstract Output decode(Input input, JsonNode body) throws IOException;

    @Override public final QueryDefinition definition() {
        return definition;
    }

    @Override public final QueryAttempt<Output> invoke(Call call, Input input) throws InterruptedException {
        final String path;
        try {
            if (input == null) throw new IllegalArgumentException("Miro input is required");
            path = path(input);
        } catch (IllegalArgumentException invalid) {
            return branch("defect", FailureKind.VALIDATION, invalid.getMessage());
        }
        try {
            String token = client.resolveToken(call);
            try (ProviderHttpResponse response = client.send(token, path)) {
                QueryAttempt<Output> status =
                        classifyStatus(response.getStatusCode(), response.getHeaders());
                if (status != null) return status;
                return read(input, response, token);
            }
        } catch (MiroClient.CredentialFailure unavailable) {
            return branch("defect", FailureKind.AUTHENTICATION, unavailable.getMessage());
        } catch (ProviderTransportException failed) {
            if (failed.getStatusCode() != null) {
                QueryAttempt<Output> status = classifyStatus(failed.getStatusCode(), failed.getHeaders());
                if (status != null) return status;
            }
            return retry(FailureKind.TRANSPORT, "Miro request failed", Duration.ZERO);
        } catch (AddressRefusalException | IOException failed) {
            return retry(FailureKind.TRANSPORT, "Miro request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<Output> read(Input input, ProviderHttpResponse response, String token)
            throws InterruptedException {
        final byte[] body;
        try {
            body = response.readBoundedBody(client.byteLimit());
        } catch (BodyTooLargeException oversized) {
            return branch("invalidResponse", FailureKind.RESPONSE_TOO_LARGE,
                    "Miro response exceeded the configured limit");
        } catch (IOException interrupted) {
            return retry(FailureKind.TRANSPORT, "Miro response was interrupted", Duration.ZERO);
        }
        try {
            String wire = StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(body)).toString();
            JsonNode document = MiroClient.JSON.readTree(wire);
            if (document == null || !document.isObject() || wire.contains(token) || reflectsToken(document, token)) {
                throw invalidDocument();
            }
            return QueryAttempt.branch(success, decode(input, document), Receipt.empty());
        } catch (IOException malformed) {
            return branch("invalidResponse", FailureKind.PROTOCOL, "Miro returned unusable JSON");
        }
    }

    private QueryAttempt<Output> classifyStatus(int status, ProviderHttpHeaders headers) {
        if (status == 200) return null;
        if (status == 429 || status == 408 || status >= 500) {
            Duration delay = headers == null ? Duration.ZERO
                    : ProviderHttp.parseRetryAfter(headers.first("Retry-After"), Instant.now());
            return status == 429
                    ? retry(FailureKind.RATE_LIMIT, "Miro rate limited the request", delay)
                    : retry(FailureKind.AVAILABILITY, "Miro is temporarily unavailable", delay);
        }
        if (status == 404 && hasNotFound) {
            return branch("notFound", FailureKind.NOT_FOUND, "Miro did not expose the resource");
        }
        return branch("providerRejected", FailureKind.PROVIDER_REJECTION, "Miro rejected the request");
    }

    private QueryAttempt<Output> branch(String name, FailureKind kind, String message) {
        return QueryAttempt.branch(name, empty, Receipt.empty(), new Failure(kind, "miro", operation, message));
    }

    private QueryAttempt<Output> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "miro", operation, message), delay);
    }

    static final class GetBoard extends MiroQuery<GetBoardInput, BoardMetadata> {
        GetBoard(MiroClient client) {
            super(client, "getBoard", "found", true, new BoardMetadata("", ""));
        }

        @Override String path(GetBoardInput input) {
            return boardPath(input.boardId);
        }

        @Override BoardMetadata decode(GetBoardInput input, JsonNode body) throws IOException {
            BoardMetadata board = board(body);
            if (!input.boardId.equals(board.id) || !"board".equals(text(body, "type"))) {
                throw invalidDocument();
            }
            return board;
        }
    }

    static final class ListBoards extends MiroQuery<ListBoardsInput, BoardsPage> {
        ListBoards(MiroClient client) {
            super(client, "listBoards", "listed", false, new BoardsPage(Collections.emptyList(), 0, 0));
        }

        @Override String path(ListBoardsInput input) {
            checkSearchText(input.query, 500);
            Map<String, List<String>> values = page(input.offset, input.limit);
            if (!input.query.isEmpty()) values.put("query", Collections.singletonList(input.query));
            return "/boards?" + ProviderHttp.encodeQueryValues(values);
        }

        @Override BoardsPage decode(ListBoardsInput input, JsonNode body) throws IOException {
            long total = total(body, input.offset);
            List<BoardMetadata> boards = new ArrayList<>();
            for (JsonNode row : data(body)) boards.add(board(row));
            return new BoardsPage(boards, input.offset, total);
        }
    }

    static final class ListBoardItems extends MiroQuery<ListBoardItemsInput, BoardItemsPage> {
        ListBoardItems(MiroClient client) {
            super(client, "listBoardItems", "listed", true, new BoardItemsPage(Collections.emptyList(), ""));
        }

        @Override String path(ListBoardItemsInput input) {
            checkSearchText(input.cursor, 1024);
            if (input.limit < 10 || input.limit > 50)
                throw new IllegalArgumentException("Miro item page size must be from 10 to 50");
            Map<String, List<String>> values = new TreeMap<>();
            values.put("limit", Collections.singletonList(Long.toString(input.limit)));
            if (!input.cursor.isEmpty()) values.put("cursor", Collections.singletonList(input.cursor));
            return boardPath(input.boardId) + "/items?" + ProviderHttp.encodeQueryValues(values);
        }

        @Override BoardItemsPage decode(ListBoardItemsInput input, JsonNode body) throws IOException {
            String cursor = text(body, "cursor");
            if (cursor.getBytes(StandardCharsets.UTF_8).length > 1024) throw invalidDocument();
            List<BoardItemMetadata> items = new ArrayList<>();
            for (JsonNode row : data(body)) items.add(item(row));
            return new BoardItemsPage(items, cursor);
        }
    }

    static final class GetBoardItem extends MiroQuery<GetBoardItemInput, BoardItemMetadata> {
        GetBoardItem(MiroClient client) {
            super(client, "getBoardItem", "found", true, new BoardItemMetadata("", "", ""));
        }

        @Override String path(GetBoardItemInput input) {
            return boardPath(input.boardId) + "/items/" + identifier(input.itemId);
        }

        @Override BoardItemMetadata decode(GetBoardItemInput input, JsonNode body) throws IOException {
            BoardItemMetadata item = item(body);
            if (!item.id.equals(input.itemId)) throw invalidDocument();
            return item;
        }
    }

    static final class ListBoardMembers extends MiroQuery<ListBoardMembersInput, BoardMembersPage> {
        ListBoardMembers(MiroClient client) {
            super(client, "listBoardMembers", "listed", true, new BoardMembersPage(Collections.emptyList(), 0, 0));
        }

        @Override String path(ListBoardMembersInput input) {
            return boardPath(input.boardId) + "/members?"
                    + ProviderHttp.encodeQueryValues(page(input.offset, input.limit));
        }

        @Override BoardMembersPage decode(ListBoardMembersInput input, JsonNode body) throws IOException {
            long total = total(body, input.offset);
            List<BoardMember> members = new ArrayList<>();
            for (JsonNode row : data(body)) {
                String id = text(row, "id");
                String role = text(row, "role");
                if (id.isEmpty() || role.isEmpty()) throw invalidDocument();
                members.add(new BoardMember(id, role));
            }
            return new BoardMembersPage(members, input.offset, total);
        }
    }

    private static Map<String, List<String>> page(long offset, long limit) {
        if (offset < 0 || limit < 1 || limit > 50)
            throw new IllegalArgumentException("Miro offset or page size is invalid");
        Map<String, List<String>> values = new TreeMap<>();
        values.put("limit", Collections.singletonList(Long.toString(limit)));
        values.put("offset", Collections.singletonList(Long.toString(offset)));
        return values;
    }

    private static String boardPath(String board) {
        return "/boards/" + identifier(board);
    }

    private static void checkSearchText(String text, int maxBytes) {
        if (!StandardCharsets.UTF_8.newEncoder().canEncode(text)
                || text.getBytes(StandardCharsets.UTF_8).length > maxBytes
                || text.indexOf('\r') >= 0 || text.indexOf('\n') >= 0)
            throw new IllegalArgumentException("Miro query or cursor exceeds its size or format limit");
    }

    private static String identifier(String text) {
        byte[] bytes = text.getBytes(StandardCharsets.UTF_8);
        if (bytes.length == 0 || bytes.length > 256 || text.equals(".") || text.equals("..")
                || !StandardCharsets.UTF_8.newEncoder().canEncode(text)
                || text.chars().anyMatch(c -> Character.isISOControl(c) || c == '/' || c == '?' || c == '#'))
            throw new IllegalArgumentException("Miro identifiers must be 1–256 printable bytes");
        StringBuilder encoded = new StringBuilder(bytes.length);
        for (byte raw : bytes) {
            int value = raw & 0xff;
            if (value >= 'a' && value <= 'z' || value >= 'A' && value <= 'Z'
                    || value >= '0' && value <= '9' || PATH_SAFE.indexOf(value) >= 0) {
                encoded.append((char) value);
            } else {
                encoded.append('%').append(HEX[value >>> 4]).append(HEX[value & 0xf]);
            }
        }
        return encoded.toString();
    }

    private static JsonNode data(JsonNode body) throws IOException {
        JsonNode data = body.path("data");
        if (!data.isArray()) throw invalidDocument();
        return data;
    }

    private static long total(JsonNode body, long requestedOffset) throws IOException {
        JsonNode offset = body.path("offset");
        JsonNode total = body.path("total");
        if (!offset.isIntegralNumber() || !offset.canConvertToLong() || offset.longValue() != requestedOffset
                || !total.isIntegralNumber() || !total.canConvertToLong() || total.longValue() < 0)
            throw invalidDocument();
        return total.longValue();
    }

    private static BoardMetadata board(JsonNode row) throws IOException {
        String id = text(row, "id");
        String name = text(row, "name");
        if (id.isEmpty() || name.codePoints().allMatch(c -> Character.isWhitespace(c) || Character.isSpaceChar(c)))
            throw invalidDocument();
        return new BoardMetadata(id, name);
    }

    private static BoardItemMetadata item(JsonNode row) throws IOException {
        String id = text(row, "id");
        String type = text(row, "type");
        JsonNode data = row.path("data");
        if (id.isEmpty() || type.isEmpty() || !data.isObject() && !data.isMissingNode() && !data.isNull())
            throw invalidDocument();
        return new BoardItemMetadata(id, type, text(data, "content"));
    }

    private static String text(JsonNode row, String field) throws IOException {
        if (!row.isObject() && !row.isMissingNode() && !row.isNull()) throw invalidDocument();
        JsonNode value = row.path(field);
        if (value.isNull() || value.isMissingNode()) return "";
        if (!value.isTextual()) throw invalidDocument();
        return value.textValue();
    }

    private static boolean reflectsToken(JsonNode node, String token) {
        if (node.isTextual()) return node.textValue().contains(token);
        for (JsonNode child : node) {
            if (reflectsToken(child, token)) return true;
        }
        return false;
    }

    private static IOException invalidDocument() {
        return new IOException("Invalid Miro provider document");
    }
}
