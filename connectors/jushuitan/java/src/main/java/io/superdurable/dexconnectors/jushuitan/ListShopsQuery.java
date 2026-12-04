// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jushuitan;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.MissingNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.*;
import java.util.*;

final class ListShopsQuery implements Query<ListShopsInput, ListShopsOutput> {
    private static final QueryDefinition DEFINITION =
            JushuitanClient.definition("listShops", QueryDefinition.class);
    private final JushuitanClient client;
    private final Clock clock;

    ListShopsQuery(JushuitanClient client) {
        this(client, Clock.systemUTC());
    }

    ListShopsQuery(JushuitanClient client, Clock clock) {
        this.client = client;
        this.clock = clock;
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<ListShopsOutput> invoke(Call call, ListShopsInput input)
            throws InterruptedException {
        if (input == null || input.pageIndex < 1 || input.pageSize < 1 || input.pageSize > 100)
            return failed("defect", FailureKind.VALIDATION, "Invalid shop page selection");
        long pageSize = input.pageSize;
        Credentials credentials;
        try {
            credentials = client.resolveCredentials(call);
        } catch (IOException | RuntimeException unavailable) {
            return credentialFailure();
        }
        if (credentials == null
                || !validKey(credentials.appKey.reveal())
                || !validKey(credentials.appSecret.reveal())
                || !validKey(credentials.accessToken.reveal())) return credentialFailure();
        Map<String, String> fields = new TreeMap<>();
        fields.put("timestamp", Long.toString(clock.instant().getEpochSecond()));
        fields.put("access_token", credentials.accessToken.reveal());
        fields.put("app_key", credentials.appKey.reveal());
        fields.put(
                "biz", "{\"page_index\":" + input.pageIndex + ",\"page_size\":" + pageSize + "}");
        fields.put("charset", "utf-8");
        fields.put("version", "2");
        StringBuilder signed = new StringBuilder(credentials.appSecret.reveal());
        fields.forEach((key, value) -> signed.append(key).append(value));
        fields.put("sign", md5(signed.toString()));
        Map<String, List<String>> form = new TreeMap<>();
        fields.forEach((key, value) -> form.put(key, Collections.singletonList(value)));
        try (ProviderHttpResponse response = client.listShops(form)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status != 200) {
                FailureKind kind =
                        status == 401
                                ? FailureKind.AUTHENTICATION
                                : status == 403
                                        ? FailureKind.AUTHORIZATION
                                        : FailureKind.PROVIDER_REJECTION;
                return failed(
                        "providerRejected",
                        kind,
                        "Provider rejected shop listing with HTTP " + status);
            }
            byte[] bytes;
            try {
                bytes = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException tooLarge) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Shop response exceeded the configured limit");
            }
            try {
                return decode(
                        input,
                        JushuitanClient.JSON.readTree(new String(bytes, StandardCharsets.UTF_8)));
            } catch (IOException invalid) {
                return malformed();
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<ListShopsOutput> decode(ListShopsInput input, JsonNode root) {
        if (root == null || !root.isObject()) return malformed();
        JsonNode code = field(root, "code");
        if (!integer(code)) return malformed();
        long error = code.longValue();
        JsonNode data = field(root, "data"),
                page = field(data, "page_index"),
                size = field(data, "page_size"),
                next = field(data, "has_next"),
                rows = field(data, "datas");
        if (!absent(data) && !data.isObject()
                || !absent(page) && !integer(page)
                || !absent(size) && !integer(size)
                || !absent(next) && !next.isBoolean()
                || !absent(rows) && !rows.isArray()) return malformed();
        List<Shop> shops = new ArrayList<>();
        for (JsonNode item : rows) {
            if (!item.isNull() && !item.isObject()) return malformed();
            JsonNode id = field(item, "shop_id"),
                    name = field(item, "shop_name"),
                    site = field(item, "shop_site");
            if (!absent(id) && !integer(id)
                    || !absent(name) && !name.isTextual()
                    || !absent(site) && !site.isTextual()) return malformed();
            if (error == 0) {
                if (id.asLong() <= 0 || name.asText("").isEmpty()) return malformed();
                shops.add(new Shop(id.longValue(), name.textValue(), site.asText("")));
            }
        }
        if (error == 199 || error == 200) return retry(FailureKind.RATE_LIMIT, Duration.ZERO);
        if (error == 150) return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        if (error != 0)
            return failed(
                    "providerRejected",
                    error == 100
                            ? FailureKind.AUTHENTICATION
                            : error == 110 || error == 190
                                    ? FailureKind.AUTHORIZATION
                                    : FailureKind.PROVIDER_REJECTION,
                    "Jushuitan rejected shop query");
        if (page.asLong() != input.pageIndex
                || size.asLong() < 1
                || size.asLong() > 100
                || !next.isBoolean()
                || !rows.isArray()) return malformed();
        return QueryAttempt.branch(
                "found",
                new ListShopsOutput(page.longValue(), size.longValue(), next.booleanValue(), shops),
                Receipt.empty(),
                null);
    }

    private static JsonNode field(JsonNode node, String key) {
        JsonNode selected = MissingNode.getInstance();
        Iterator<Map.Entry<String, JsonNode>> fields = node.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            if (key.equalsIgnoreCase(field.getKey())) selected = field.getValue();
        }
        return selected;
    }

    private static boolean integer(JsonNode node) {
        return node.isIntegralNumber() && node.canConvertToLong();
    }

    private static boolean absent(JsonNode node) {
        return node.isMissingNode() || node.isNull();
    }

    private static boolean validKey(String key) {
        return !key.isEmpty()
                && key.length() <= 1024
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static String md5(String text) {
        try {
            return String.format(
                    Locale.ROOT,
                    "%032x",
                    new java.math.BigInteger(
                            1,
                            MessageDigest.getInstance("MD5")
                                    .digest(text.getBytes(StandardCharsets.UTF_8))));
        } catch (NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException(unavailable);
        }
    }

    private QueryAttempt<ListShopsOutput> credentialFailure() {
        return failed("defect", FailureKind.AUTHENTICATION, "Shop credentials unavailable");
    }

    private QueryAttempt<ListShopsOutput> malformed() {
        return failed(
                "invalidResponse", FailureKind.PROTOCOL, "Provider returned invalid shop data");
    }

    private QueryAttempt<ListShopsOutput> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListShopsOutput(0, 0, false, Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "jushuitan", "listShops", message));
    }

    private QueryAttempt<ListShopsOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "jushuitan", "listShops", "Shop query must be retried"), delay);
    }
}
