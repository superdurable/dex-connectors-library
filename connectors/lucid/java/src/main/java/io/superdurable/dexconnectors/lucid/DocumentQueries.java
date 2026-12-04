// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;

import java.io.UnsupportedEncodingException;
import java.net.URI;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.Pattern;

final class DocumentQueries {
    private static final Pattern DOCUMENT_ID =
            Pattern.compile(
                    "[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}");
    private static final DocumentsPage EMPTY_PAGE = new DocumentsPage(Collections.emptyList(), "");

    private DocumentQueries() {}

    static Query<ListDocumentsInput, DocumentsPage> listDocuments(LucidClient client) {
        return new DocumentQuery<>(
                client,
                "listDocuments",
                "listed",
                EMPTY_PAGE,
                input -> searchPath(input.pageToken),
                input -> searchBody(""),
                (input, body, link) -> page(body, link));
    }

    static Query<GetDocumentInput, DocumentDetails> getDocument(LucidClient client) {
        return new DocumentQuery<>(
                client,
                "getDocument",
                "found",
                new DocumentDetails("", "", "", 0, 0, false),
                input -> DOCUMENT_ID.matcher(input.id).matches() ? "/documents/" + input.id : null,
                input -> null,
                (input, body, link) -> details(input.id, body));
    }

    static Query<SearchDocumentsInput, DocumentsPage> searchDocuments(LucidClient client) {
        return new DocumentQuery<>(
                client,
                "searchDocuments",
                "listed",
                EMPTY_PAGE,
                input -> {
                    String keywords = trimSpace(input.keywords);
                    if (keywords.isEmpty() || keywords.codePointCount(0, keywords.length()) > 400)
                        return null;
                    return searchPath(input.pageToken);
                },
                input -> searchBody(trimSpace(input.keywords)),
                (input, body, link) -> page(body, link));
    }

    private static String searchPath(String cursor) {
        if (!validToken(cursor)) return null;
        Map<String, List<String>> query = new TreeMap<>();
        query.put("pageSize", Collections.singletonList("200"));
        if (!cursor.isEmpty()) query.put("pageToken", Collections.singletonList(cursor));
        return "/documents/search?" + ProviderHttp.encodeQueryValues(query);
    }

    private static byte[] searchBody(String keywords) {
        ObjectNode body = LucidClient.JSON.createObjectNode().put("excludeTrashed", true);
        if (!keywords.isEmpty()) body.put("keywords", keywords);
        return body.toString().getBytes(StandardCharsets.UTF_8);
    }

    private static DocumentsPage page(JsonNode body, String link) {
        if (body == null || !body.isArray())
            throw new IllegalArgumentException("missing documents array");
        List<DocumentMetadata> documents = new ArrayList<>();
        for (JsonNode item : body) {
            String id = text(item, "documentId"), title = text(item, "title");
            if (id.isEmpty() || trimSpace(title).isEmpty())
                throw new IllegalArgumentException("missing document identity");
            documents.add(new DocumentMetadata(id, title));
        }
        return new DocumentsPage(documents, nextToken(link));
    }

    private static DocumentDetails details(String requested, JsonNode body) {
        String id = text(body, "documentId"),
                title = text(body, "title"),
                product = text(body, "product");
        if (!id.equalsIgnoreCase(requested)
                || trimSpace(title).isEmpty()
                || !Arrays.asList("lucidchart", "lucidscale", "lucidspark").contains(product))
            throw new IllegalArgumentException("invalid document identity or product");
        JsonNode canEdit = field(body, "canEdit");
        if (canEdit != null && !canEdit.isNull() && !canEdit.isBoolean())
            throw new IllegalArgumentException("invalid canEdit");
        return new DocumentDetails(
                id,
                title,
                product,
                count(body, "version"),
                count(body, "pageCount"),
                canEdit != null && canEdit.asBoolean());
    }

    private static String nextToken(String link) {
        if (link == null || link.isEmpty()) return "";
        for (String segment : link.split(",", -1)) {
            String[] parts = segment.split(";", -1);
            if (parts.length < 2) throw new IllegalArgumentException("invalid Link header");
            boolean next = false;
            for (int i = 1; i < parts.length; i++) {
                String attribute = trimSpace(parts[i]);
                next |= attribute.equals("rel=next") || attribute.equals("rel=\"next\"");
            }
            if (!next) continue;
            String target = trimSpace(parts[0]);
            if (!target.startsWith("<") || !target.endsWith(">"))
                throw new IllegalArgumentException("invalid next URL");
            String raw = target.substring(1, target.length() - 1);
            if (raw.chars().anyMatch(c -> c < 32 || c == 127))
                throw new IllegalArgumentException("invalid next URL");
            int fragment = raw.indexOf('#');
            String location = fragment < 0 ? raw : raw.substring(0, fragment);
            int queryStart = location.indexOf('?');
            if (queryStart < 0) throw new IllegalArgumentException("missing page token");
            URI uri = URI.create(location.substring(0, queryStart));
            if (!"https".equalsIgnoreCase(uri.getScheme())
                    || !"api.lucid.co".equals(uri.getHost())
                    || uri.getPort() != -1
                    || !Arrays.asList("/v1/documents/search", "/documents/search")
                            .contains(uri.getPath()))
                throw new IllegalArgumentException("invalid next URL");
            String token = null;
            for (String pair : location.substring(queryStart + 1).split("&")) {
                if (INVALID_ESCAPE.matcher(pair).find() || pair.indexOf(';') >= 0) continue;
                String[] fields = pair.split("=", 2);
                if (!decode(fields[0]).equals("pageToken")) continue;
                if (token != null || fields.length != 2)
                    throw new IllegalArgumentException("invalid page token");
                token = decodeToken(fields[1]);
            }
            if (token == null || token.isEmpty() || !validToken(token))
                throw new IllegalArgumentException("invalid page token");
            return token;
        }
        return "";
    }

    private static String decode(String value) {
        try {
            return URLDecoder.decode(value, "UTF-8");
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
    }

    private static final Pattern INVALID_ESCAPE = Pattern.compile("%(?![0-9a-fA-F]{2})");

    private static String decodeToken(String raw) {
        try {
            String octets =
                    new String(raw.getBytes(StandardCharsets.UTF_8), StandardCharsets.ISO_8859_1);
            byte[] decoded =
                    URLDecoder.decode(octets, "ISO-8859-1").getBytes(StandardCharsets.ISO_8859_1);
            return StandardCharsets.UTF_8
                    .newDecoder()
                    .decode(java.nio.ByteBuffer.wrap(decoded))
                    .toString();
        } catch (java.nio.charset.CharacterCodingException invalid) {
            throw new IllegalArgumentException("invalid UTF-8 page token");
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
    }

    private static boolean validToken(String value) {
        return value.getBytes(StandardCharsets.UTF_8).length <= 2048
                && value.codePoints()
                        .noneMatch(c -> Character.isISOControl(c) || c >= 0xd800 && c <= 0xdfff);
    }

    private static String trimSpace(String value) {
        int start = 0, end = value.length();
        while (start < end && space(value.charAt(start))) start++;
        while (end > start && space(value.charAt(end - 1))) end--;
        return value.substring(start, end);
    }

    private static boolean space(char c) {
        return c >= 9 && c <= 13 || c == 0x85 || Character.isSpaceChar(c);
    }

    private static JsonNode field(JsonNode row, String key) {
        if (row == null || !row.isObject()) throw new IllegalArgumentException("invalid document");
        JsonNode found = null;
        Iterator<Map.Entry<String, JsonNode>> fields = row.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            if (field.getKey().equalsIgnoreCase(key)) found = field.getValue();
        }
        return found;
    }

    private static String text(JsonNode row, String key) {
        JsonNode value = field(row, key);
        if (value == null || !value.isTextual())
            throw new IllegalArgumentException("invalid document string");
        return value.textValue();
    }

    private static long count(JsonNode row, String key) {
        JsonNode value = field(row, key);
        if (value == null || value.isNull()) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("invalid document count");
        return value.longValue();
    }
}
