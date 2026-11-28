// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.instagrambusiness;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.MissingNode;

import io.superdurable.dexconnectors.sdk.Query;

import java.io.UnsupportedEncodingException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class InstagramQueries {
    private static final String MEDIA_FIELDS = "id%2Ccaption%2Cmedia_type%2Ctimestamp%2Cpermalink";

    private InstagramQueries() {}

    static Query<GetAccountInput, InstagramAccount> getAccount(InstagramBusinessClient client) {
        return new GraphQuery<>(
                client,
                "getAccount",
                "found",
                new InstagramAccount("", "", 0),
                input ->
                        validID(input.igUserId)
                                ? "/" + input.igUserId + "?fields=id%2Cusername%2Cmedia_count"
                                : null,
                InstagramQueries::account);
    }

    static Query<GetMediaInput, InstagramMedia> getMedia(InstagramBusinessClient client) {
        return new GraphQuery<>(
                client,
                "getMedia",
                "found",
                new InstagramMedia("", "", "", "", ""),
                input ->
                        validID(input.mediaId)
                                ? "/" + input.mediaId + "?fields=" + MEDIA_FIELDS
                                : null,
                InstagramQueries::media);
    }

    static Query<ListMediaInput, MediaListPage> listMedia(InstagramBusinessClient client) {
        return new GraphQuery<>(
                client,
                "listMedia",
                "listed",
                new MediaListPage(Collections.emptyList(), ""),
                InstagramQueries::pagePath,
                InstagramQueries::page);
    }

    private static String pagePath(ListMediaInput input) {
        if (!validID(input.igUserId)
                || byteLength(input.after) > 4096
                || input.after.indexOf(0) >= 0
                || input.after.contains("\n")
                || input.after.contains("\r")) return null;
        String query = "fields=" + MEDIA_FIELDS + "&limit=100";
        try {
            if (!input.after.isEmpty())
                query =
                        "after="
                                + URLEncoder.encode(input.after, "UTF-8")
                                        .replace("*", "%2A")
                                        .replace("%7E", "~")
                                + "&"
                                + query;
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
        return "/" + input.igUserId + "/media?" + query;
    }

    private static InstagramAccount account(JsonNode object) {
        String id = text(object, "id"), username = text(object, "username");
        JsonNode count = field(object, "media_count");
        if (!validID(id)
                || username.isEmpty()
                || !count.isIntegralNumber()
                || !count.canConvertToLong()
                || count.longValue() < 0) throw new IllegalArgumentException();
        return new InstagramAccount(id, username, count.longValue());
    }

    private static MediaListPage page(JsonNode object) {
        JsonNode items = field(object, "data");
        if (!items.isArray() || items.size() > 100) throw new IllegalArgumentException();
        JsonNode paging = optionalObject(object, "paging");
        String after = text(optionalObject(paging, "cursors"), "after");
        if (byteLength(after) > 4096) throw new IllegalArgumentException();
        List<InstagramMedia> media = new ArrayList<>(items.size());
        for (JsonNode item : items) media.add(media(item));
        return new MediaListPage(media, after);
    }

    private static InstagramMedia media(JsonNode object) {
        String id = text(object, "id"),
                type = text(object, "media_type"),
                timestamp = text(object, "timestamp"),
                link = text(object, "permalink");
        if (!validID(id)
                || type.isEmpty()
                || timestamp.isEmpty()
                || !(link.isEmpty() || link.startsWith("https://")))
            throw new IllegalArgumentException();
        return new InstagramMedia(id, text(object, "caption"), timestamp, link, type);
    }

    private static JsonNode optionalObject(JsonNode parent, String name) {
        JsonNode value = field(parent, name);
        if (value.isMissingNode() || value.isNull())
            return InstagramBusinessClient.JSON.createObjectNode();
        if (!value.isObject()) throw new IllegalArgumentException();
        return value;
    }

    static JsonNode field(JsonNode object, String name) {
        if (object == null || !object.isObject()) throw new IllegalArgumentException();
        JsonNode result = MissingNode.getInstance();
        Iterator<Map.Entry<String, JsonNode>> entries = object.fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> item = entries.next();
            if (item.getKey().equalsIgnoreCase(name)) result = item.getValue();
        }
        return result;
    }

    private static String text(JsonNode object, String name) {
        JsonNode value = field(object, name);
        if (value.isNull() || value.isMissingNode()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException();
        return value.textValue();
    }

    private static boolean validID(String id) {
        return id != null && id.matches("[0-9]{1,40}");
    }

    private static int byteLength(String value) {
        return value.getBytes(StandardCharsets.UTF_8).length;
    }
}
