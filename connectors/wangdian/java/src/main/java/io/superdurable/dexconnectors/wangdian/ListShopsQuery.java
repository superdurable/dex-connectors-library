// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wangdian;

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
            WangdianClient.definition("listShops", QueryDefinition.class);
    private final WangdianClient client;
    private final Clock clock;

    ListShopsQuery(WangdianClient client) {
        this(client, Clock.systemUTC());
    }

    ListShopsQuery(WangdianClient client, Clock clock) {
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
        Credentials credentials;
        try {
            credentials = client.resolveCredentials(call);
        } catch (IOException | RuntimeException unavailable) {
            return credentialFailure();
        }
        if (credentials == null
                || !validKey(credentials.sid.reveal())
                || !validKey(credentials.appKey.reveal())
                || !validKey(credentials.appSecret.reveal())) return credentialFailure();
        long pageSize = input == null || input.pageSize == 0 ? 30 : input.pageSize;
        if (input == null
                || input.page < 0
                || input.page > 1000000
                || pageSize < 1
                || pageSize > 100)
            return failed("defect", FailureKind.VALIDATION, "Invalid shop page selection");
        Map<String, String> fields = new TreeMap<>();
        fields.put("timestamp", Long.toString(clock.instant().getEpochSecond()));
        fields.put("sid", credentials.sid.reveal());
        fields.put("appkey", credentials.appKey.reveal());
        fields.put("page_no", Long.toString(input.page));
        fields.put("page_size", Long.toString(pageSize));
        StringJoiner segments = new StringJoiner(";");
        fields.forEach((key, value) ->
                segments.add(
                        String.format(
                                Locale.ROOT,
                                "%02d-%s:%04d-%s",
                                key.length(),
                                key,
                                value.length(),
                                value)));
        String signed = segments.toString() + credentials.appSecret.reveal();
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
            byte[] bytes;
            try {
                bytes = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException tooLarge) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Shop response exceeded the configured limit");
            }
            if (status != 200) {
                FailureKind kind =
                        status == 401
                                ? FailureKind.AUTHENTICATION
                                : status == 403
                                        ? FailureKind.AUTHENTICATION
                                        : FailureKind.PROVIDER_REJECTION;
                return failed(
                        "providerRejected",
                        kind,
                        "Provider rejected shop listing with HTTP " + status);
            }
            try {
                return decode(input, pageSize, readShopDocument(bytes));
            } catch (IOException invalid) {
                return malformed();
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private static JsonNode readShopDocument(byte[] bytes) throws IOException {
        try (com.fasterxml.jackson.core.JsonParser parser =
                        WangdianClient.JSON.createParser(
                                new String(bytes, StandardCharsets.UTF_8));
                com.fasterxml.jackson.databind.util.TokenBuffer tokens =
                        new com.fasterxml.jackson.databind.util.TokenBuffer(parser)) {
            while (parser.nextToken() != null) {
                String name = parser.currentName();
                if (parser.currentToken().isNumeric()
                        && ("shop_id".equalsIgnoreCase(name)
                                || "auth_state".equalsIgnoreCase(name))) {
                    // Wangdian validates the original decimal spelling, including the sign and
                    // exponent.
                    tokens.writeString(parser.getText());
                } else {
                    tokens.copyCurrentEvent(parser);
                }
            }
            try (com.fasterxml.jackson.core.JsonParser buffered = tokens.asParser()) {
                return WangdianClient.JSON.readTree(buffered);
            }
        }
    }

    private QueryAttempt<ListShopsOutput> decode(
            ListShopsInput input, long pageSize, JsonNode root) {
        if (root == null || !root.isObject()) return malformed();
        JsonNode code = field(root, "code");
        if (!integer(code)) return malformed();
        long error = code.longValue();
        JsonNode rows = field(root, "shoplist"), total = field(root, "total_count");
        if (!absent(rows) && !rows.isArray() || !absent(total) && !integer(total))
            return malformed();
        List<ShopSummary> shops = new ArrayList<>();
        for (JsonNode item : rows) {
            if (!item.isNull() && !item.isObject()) return malformed();
            JsonNode number = field(item, "shop_no"),
                    name = field(item, "shop_name"),
                    platform = field(item, "platform_id");
            if (!absent(number) && !number.isTextual()
                    || !absent(name) && !name.isTextual()
                    || !absent(platform) && !integer(platform)) return malformed();
            if (error == 0) {
                String id = integerText(field(item, "shop_id")),
                        stateText = integerText(field(item, "auth_state"));
                if (id.isEmpty()
                        || stateText.isEmpty()
                        || !withinBytes(number.asText(""), 50)
                        || !withinBytes(name.asText(""), 128)
                        || platform.asLong() < 0) return malformed();
                java.math.BigInteger state = new java.math.BigInteger(stateText);
                if (state.compareTo(java.math.BigInteger.valueOf(3)) > 0) return malformed();
                shops.add(
                        new ShopSummary(
                                id,
                                number.textValue(),
                                name.textValue(),
                                platform.asLong(),
                                state.longValue()));
            }
        }
        if (error == 1012 || error == 1013) return retry(FailureKind.RATE_LIMIT, Duration.ZERO);
        if (error == 1020
                || error == 1030
                || error == 1040
                || error == 1060
                || error == 1200
                || error == 1510
                || error == 1520
                || error == 1530) return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        if (error != 0)
            return failed(
                    "providerRejected",
                    error == 1090
                                    || error == 1500
                                    || error == 1600
                                    || error == 1610
                                    || error == 2080
                                    || error == 2090
                                    || error == 2100
                            ? FailureKind.AUTHENTICATION
                            : FailureKind.PROVIDER_REJECTION,
                    "Wangdian rejected shop query");
        if (!rows.isArray() || !integer(total) || total.longValue() < 0 || shops.size() > pageSize)
            return malformed();
        boolean hasNext = (input.page + 1) * pageSize < total.longValue();
        if (hasNext && (shops.isEmpty() || input.page == 1000000)) return malformed();
        return QueryAttempt.branch(
                "listed",
                new ListShopsOutput(total.longValue(), hasNext ? input.page + 1 : 0, shops),
                Receipt.empty(),
                null);
    }

    private static boolean withinBytes(String text, int maximum) {
        return !text.isEmpty() && text.getBytes(StandardCharsets.UTF_8).length <= maximum;
    }

    private static String integerText(JsonNode node) {
        if (!node.isTextual() && !node.isIntegralNumber()) return "";
        String text = node.asText();
        return text.matches("[0-9]{1,30}") ? text : "";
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
                && key.length() <= 2048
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
                new ListShopsOutput(0, 0, Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "wangdian", "listShops", message));
    }

    private QueryAttempt<ListShopsOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "wangdian", "listShops", "Shop query must be retried"), delay);
    }
}
