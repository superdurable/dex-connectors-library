// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.meituan;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.*;
import java.util.*;

final class QueryOrderStatusQuery implements Query<QueryOrderStatusInput, OrderStatusResult> {
    private final MeituanClient client;
    private final Clock clock;
    private static final QueryDefinition DEFINITION =
            MeituanClient.definition("queryOrderStatus", QueryDefinition.class);

    QueryOrderStatusQuery(MeituanClient client) {
        this(client, Clock.systemUTC());
    }

    QueryOrderStatusQuery(MeituanClient client, Clock clock) {
        this.client = client;
        this.clock = clock;
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<OrderStatusResult> invoke(Call call, QueryOrderStatusInput input)
            throws InterruptedException {
        if (input == null || input.deliveryId <= 0 || !validOrder(input.meituanOrderId))
            return failed(
                    "defect",
                    FailureKind.VALIDATION,
                    "Meituan delivery order identifiers are invalid");
        Credentials credentials;
        try {
            credentials = client.resolveCredentials(call);
        } catch (IOException | RuntimeException unavailable) {
            return credentialFailure();
        }
        if (credentials == null
                || !validKey(credentials.appKey)
                || !validKey(credentials.secret.reveal())) return credentialFailure();
        Map<String, List<String>> form = new TreeMap<>();
        put(form, "appkey", credentials.appKey);
        put(form, "timestamp", Long.toString(clock.instant().getEpochSecond()));
        put(form, "version", "1.0");
        put(form, "delivery_id", Long.toString(input.deliveryId));
        put(form, "mt_peisong_id", input.meituanOrderId);
        StringBuilder signed = new StringBuilder(credentials.secret.reveal());
        form.forEach((key, values) -> signed.append(key).append(values.get(0)));
        try {
            put(
                    form,
                    "sign",
                    hex(
                            MessageDigest.getInstance("SHA-1")
                                    .digest(signed.toString().getBytes(StandardCharsets.UTF_8))));
        } catch (NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException(unavailable);
        }
        try (ProviderHttpResponse reply = client.postForm("/api/order/status/query", form)) {
            int status = reply.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            reply.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            byte[] bytes;
            try {
                bytes = reply.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException tooLarge) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Meituan response exceeded the configured limit");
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
                    case 400:
                    case 404:
                    case 412:
                        kind = FailureKind.VALIDATION;
                        break;
                    default:
                        kind = FailureKind.PROVIDER_REJECTION;
                }
                return failed("providerRejected", kind, "Meituan rejected HTTP " + status);
            }
            try {
                return decode(
                        input,
                        MeituanClient.JSON.readTree(new String(bytes, StandardCharsets.UTF_8)),
                        delay);
            } catch (IOException invalid) {
                return malformed();
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<OrderStatusResult> decode(
            QueryOrderStatusInput input, JsonNode row, Duration delay) {
        if (row == null || !row.isObject()) return malformed();
        JsonNode code = field(row, "code"), data = field(row, "data");
        if (!integer(code) || !(data.isObject() || absent(data))) return malformed();
        JsonNode delivery = field(data, "delivery_id"),
                order = field(data, "mt_peisong_id"),
                merchant = field(data, "order_id"),
                status = field(data, "status"),
                time = field(data, "operate_time");
        if (!(absent(delivery) || integer(delivery))
                || !(absent(order) || order.isTextual())
                || !(absent(merchant) || merchant.isTextual())
                || !(absent(status) || integer(status))
                || !(absent(time) || integer(time))) return malformed();
        if (code.longValue() == 11) return retry(FailureKind.RATE_LIMIT, delay);
        if (code.longValue() != 0)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Meituan rejected order query");
        if (delivery.asLong() != input.deliveryId
                || !input.meituanOrderId.equals(order.textValue())
                || !validOrder(merchant.asText(""))
                || time.asLong() <= 0
                || !integer(status)) return malformed();
        long state = status.longValue();
        if (state != 0 && state != 20 && state != 30 && state != 50 && state != 99)
            return malformed();
        return QueryAttempt.branch(
                "found",
                new OrderStatusResult(
                        input.deliveryId,
                        input.meituanOrderId,
                        merchant.textValue(),
                        state,
                        time.longValue()),
                Receipt.empty(),
                null);
    }

    private static boolean integer(JsonNode field) {
        return field.isIntegralNumber() && field.canConvertToLong();
    }

    private static boolean absent(JsonNode field) {
        return field.isNull() || field.isMissingNode();
    }

    private static boolean validOrder(String value) {
        return !value.isEmpty()
                && value.length() <= 32
                && value.chars().allMatch(c -> c >= 0x21 && c <= 0x7e);
    }

    private static void put(Map<String, List<String>> form, String name, String value) {
        form.put(name, Collections.singletonList(value));
    }

    private static JsonNode field(JsonNode row, String name) {
        JsonNode result = com.fasterxml.jackson.databind.node.MissingNode.getInstance();
        Iterator<Map.Entry<String, JsonNode>> values = row.fields();
        while (values.hasNext()) {
            Map.Entry<String, JsonNode> value = values.next();
            if (name.equalsIgnoreCase(value.getKey())) result = value.getValue();
        }
        return result;
    }

    private static boolean space(int c) {
        return c >= 9 && c <= 13 || c == 0x85 || Character.isSpaceChar(c);
    }

    private static boolean validKey(String key) {
        return !key.isEmpty()
                && key.getBytes(StandardCharsets.UTF_8).length <= 2048
                && !space(key.codePointAt(0))
                && !space(key.codePointBefore(key.length()));
    }

    private QueryAttempt<OrderStatusResult> malformed() {
        return failed(
                "invalidResponse",
                FailureKind.PROTOCOL,
                "Meituan returned an invalid order response");
    }

    private QueryAttempt<OrderStatusResult> credentialFailure() {
        return failed("defect", FailureKind.AUTHENTICATION, "Meituan credentials unavailable");
    }

    private QueryAttempt<OrderStatusResult> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new OrderStatusResult(0, "", "", 0, 0),
                Receipt.empty(),
                new Failure(kind, "meituan", "queryOrderStatus", message));
    }

    private QueryAttempt<OrderStatusResult> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(
                        kind,
                        "meituan",
                        "queryOrderStatus",
                        "Meituan order request must be retried"),
                delay);
    }

    private static String hex(byte[] bytes) {
        StringBuilder text = new StringBuilder(bytes.length * 2);
        for (byte b : bytes) {
            text.append(Character.forDigit((b >>> 4) & 15, 16));
            text.append(Character.forDigit(b & 15, 16));
        }
        return text.toString();
    }
}
