// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.databind.JsonNode;

import java.io.IOException;
import java.util.ArrayList;
import java.util.List;

final class NetlifyResponses {
    private NetlifyResponses() {}

    static Site site(byte[] body) throws IOException {
        Site site = site(NetlifyClient.JSON.readTree(body));
        if (site.id.isEmpty()) throw new IOException("missing site ID");
        return site;
    }

    static Deploy deploy(byte[] body) throws IOException {
        JsonNode node = NetlifyClient.JSON.readTree(body);
        Deploy deploy = deploy(node);
        if (deploy.id.isEmpty() || node.hasNonNull("error"))
            throw new IOException("invalid deploy receipt");
        return deploy;
    }

    static DeletedSite deleted(byte[] body, String id) throws IOException {
        if (body.length != 0) throw new IOException("contradictory deletion receipt");
        return new DeletedSite(id);
    }

    interface ItemDecoder<T> {
        T decode(JsonNode node) throws IOException;
    }

    static <T> List<T> page(byte[] body, ItemDecoder<T> decode) throws IOException {
        JsonNode node = NetlifyClient.JSON.readTree(body);
        if (node == null || !node.isArray()) throw new IOException("expected array");
        List<T> items = new ArrayList<>();
        for (JsonNode item : node) items.add(decode.decode(item));
        return items;
    }

    static Site site(JsonNode node) throws IOException {
        return new Site(
                field(node, "id"),
                field(node, "name"),
                field(node, "url"),
                field(node, "admin_url"));
    }

    static Deploy deploy(JsonNode node) throws IOException {
        return new Deploy(
                field(node, "id"),
                field(node, "site_id"),
                field(node, "state"),
                field(node, "url"));
    }

    private static String field(JsonNode node, String name) throws IOException {
        if (node == null || !(node.isObject() || node.isNull()))
            throw new IOException("expected object");
        JsonNode value = node.path(name);
        if (value.isMissingNode() || value.isNull()) return "";
        if (!value.isTextual()) throw new IOException("expected text");
        return value.textValue();
    }

    static boolean isDefiniteRefusal(int status, byte[] body) {
        switch (status) {
            case 400:
            case 401:
            case 403:
            case 404:
            case 411:
            case 413:
            case 414:
            case 415:
            case 422:
                break;
            default:
                return false;
        }
        try {
            JsonNode node = NetlifyClient.JSON.readTree(body);
            return field(node, "id").isEmpty() && !field(node, "message").trim().isEmpty();
        } catch (IOException invalid) {
            return false;
        }
    }

    static boolean containsCredential(JsonNode node, String token) {
        if (node.isTextual()) return node.textValue().contains(token);
        for (JsonNode child : node) if (containsCredential(child, token)) return true;
        return false;
    }
}
