// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xtwitter;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.MissingNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;

import java.nio.charset.StandardCharsets;
import java.util.*;

final class XQueries {
    private XQueries() {}

    static Query<GetUserInput, UserMetadata> getUser(XClient client) {
        return new XReadQuery<>(
                client,
                "getUser",
                "found",
                new UserMetadata("", "", ""),
                input ->
                        input.username.matches("[A-Za-z0-9_]{1,15}")
                                ? "/users/by/username/" + input.username
                                : null,
                XQueries::user);
    }

    static Query<GetPostInput, PostMetadata> getPost(XClient client) {
        return new XReadQuery<>(
                client,
                "getPost",
                "found",
                new PostMetadata("", ""),
                input -> validId(input.postId) ? "/tweets/" + input.postId : null,
                (document, input) -> {
                    PostMetadata post = post(field(document, "data"));
                    if (!input.postId.equals(post.id))
                        throw new IllegalArgumentException("Post ID differs");
                    return post;
                });
    }

    static Query<SearchRecentPostsInput, PostPage> searchRecentPosts(XClient client) {
        return new XReadQuery<>(
                client,
                "searchRecentPosts",
                "found",
                new PostPage(Collections.emptyList(), ""),
                XQueries::searchPath,
                (document, input) -> page(document));
    }

    private static String searchPath(SearchRecentPostsInput input) {
        if (!hasText(input.query)
                || bytes(input.query) > 4096
                || bytes(input.nextToken) > 2048
                || input.maxResults != 0 && (input.maxResults < 10 || input.maxResults > 100))
            return null;
        Map<String, List<String>> params = new TreeMap<>();
        params.put("query", Collections.singletonList(input.query));
        if (input.maxResults != 0)
            params.put("max_results", Collections.singletonList(Long.toString(input.maxResults)));
        if (!input.nextToken.isEmpty())
            params.put("next_token", Collections.singletonList(input.nextToken));
        return "/tweets/search/recent?" + ProviderHttp.encodeQueryValues(params);
    }

    static FailureKind lookupProblem(JsonNode document, boolean user) {
        JsonNode errors = field(document, "errors");
        if (!absent(errors) && !errors.isArray())
            throw new IllegalArgumentException("Invalid X errors");
        FailureKind selected = null;
        for (JsonNode error : errors) {
            if (!error.isNull() && !error.isObject())
                throw new IllegalArgumentException("Invalid X problem");
            String type = text(error, "type");
            for (String prefix :
                    Arrays.asList(
                            "https://api.x.com/2/problems/",
                            "https://api.twitter.com/2/problems/")) {
                if (!type.startsWith(prefix)) continue;
                String reason = type.substring(prefix.length());
                if (user && selected != null) continue;
                if (reason.equals("resource-not-found")) selected = FailureKind.NOT_FOUND;
                if (selected == null
                        && (reason.equals("not-authorized-for-resource")
                                || reason.equals("client-forbidden")))
                    selected = FailureKind.PROVIDER_REJECTION;
            }
        }
        return absent(field(document, "data")) ? selected : null;
    }

    private static UserMetadata user(JsonNode document, GetUserInput input) {
        JsonNode data = field(document, "data");
        String id = text(data, "id"), name = text(data, "name"), username = text(data, "username");
        if (!validId(id) || !hasText(name) || !equalHandle(input.username, username))
            throw new IllegalArgumentException("Invalid X user profile");
        return new UserMetadata(id, name, username);
    }

    private static boolean equalHandle(String requested, String returned) {
        return requested
                .toLowerCase(Locale.ROOT)
                .equals(returned.toLowerCase(Locale.ROOT).replace('ſ', 's'));
    }

    private static PostMetadata post(JsonNode data) {
        String id = text(data, "id"), text = text(data, "text");
        if (!validId(id) || !hasText(text)) throw new IllegalArgumentException("Invalid X Post");
        return new PostMetadata(id, text);
    }

    private static PostPage page(JsonNode document) {
        JsonNode meta = field(document, "meta"),
                data = field(document, "data"),
                count = field(meta, "result_count");
        if (!meta.isObject()
                || !absent(data) && !data.isArray()
                || !absent(count) && (!count.isIntegralNumber() || !count.canConvertToLong())
                || count.asLong(0) != data.size())
            throw new IllegalArgumentException("Invalid X search page");
        List<PostMetadata> posts = new ArrayList<>();
        for (JsonNode row : data) posts.add(post(row));
        return new PostPage(posts, text(meta, "next_token"));
    }

    private static boolean hasText(String text) {
        return text.codePoints()
                .anyMatch(ch -> !(ch >= 9 && ch <= 13 || ch == 0x85 || Character.isSpaceChar(ch)));
    }

    private static boolean validId(String value) {
        return value.matches("[1-9][0-9]{0,19}");
    }

    private static int bytes(String text) {
        return text.getBytes(StandardCharsets.UTF_8).length;
    }

    private static boolean absent(JsonNode value) {
        return value.isMissingNode() || value.isNull();
    }

    private static String text(JsonNode object, String name) {
        JsonNode value = field(object, name);
        if (absent(value)) return "";
        if (!value.isTextual()) throw new IllegalArgumentException("Invalid X text field");
        return value.textValue();
    }

    private static JsonNode field(JsonNode object, String name) {
        JsonNode selected = MissingNode.getInstance();
        if (object == null) return selected;
        Iterator<Map.Entry<String, JsonNode>> fields = object.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            if (field.getKey().equalsIgnoreCase(name)) selected = field.getValue();
        }
        return selected;
    }
}
