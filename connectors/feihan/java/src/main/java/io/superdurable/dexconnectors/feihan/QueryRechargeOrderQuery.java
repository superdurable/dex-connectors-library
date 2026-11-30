// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.feihan;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.*;
import java.util.*;

final class QueryRechargeOrderQuery implements Query<QueryRechargeOrderInput, RechargeOrderResult> {
    private final FeihanClient client;
    private static final QueryDefinition DEFINITION =
            FeihanClient.definition("queryRechargeOrder", QueryDefinition.class);

    QueryRechargeOrderQuery(FeihanClient client) {
        this.client = client;
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<RechargeOrderResult> invoke(Call call, QueryRechargeOrderInput input)
            throws InterruptedException {
        String order = input == null ? "" : input.merchantOrderId;
        if (!order.matches("[!-~]{1,64}"))
            return failed("defect", FailureKind.VALIDATION, "Feihan merchant order ID is invalid");
        Credentials credentials;
        try {
            credentials = client.resolveCredentials(call);
        } catch (IOException | RuntimeException unavailable) {
            return credentialFailure();
        }
        if (credentials == null
                || !credentials.projectId.matches("A[A-Z0-9]{1,31}")
                || !validSecret(credentials.password.reveal())
                || !validSecret(credentials.keyStr.reveal())) return credentialFailure();
        try (ProviderHttpResponse reply = client.queryOrder(envelope(order, credentials))) {
            int status = reply.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            reply.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429)
                return retry(FailureKind.RATE_LIMIT, delay, "Feihan rate limited order query");
            if (status == 408 || status >= 500)
                return retry(
                        FailureKind.AVAILABILITY,
                        delay,
                        "Feihan order API is temporarily unavailable");
            byte[] body;
            try {
                body = reply.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException tooLarge) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Feihan response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(
                        FailureKind.AVAILABILITY,
                        Duration.ZERO,
                        "Feihan order response was interrupted");
            }
            if (status != 200)
                return failed(
                        "providerRejected",
                        httpFailure(status),
                        "Feihan rejected order query with HTTP " + status);
            try {
                return decode(
                        order,
                        FeihanClient.JSON.readTree(new String(body, StandardCharsets.UTF_8)));
            } catch (IOException invalid) {
                return malformed();
            }
        } catch (IOException transport) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO, "Feihan order request failed");
        }
    }

    private static byte[] envelope(String order, Credentials credentials) throws IOException {
        String passwordHash = md5(credentials.password.reveal());
        String signature =
                md5(credentials.projectId + passwordHash + order + credentials.keyStr.reveal())
                        .toUpperCase(Locale.ROOT);
        String encodedOrder =
                URLEncoder.encode(order, "UTF-8").replace("*", "%2A").replace("%7E", "~");
        return ("format=json&md5_str="
                        + signature
                        + "&sporder_id="
                        + encodedOrder
                        + "&userid="
                        + credentials.projectId
                        + "&userpws="
                        + passwordHash
                        + "&version=6.0")
                .getBytes(StandardCharsets.UTF_8);
    }

    private static String md5(String value) {
        try {
            return hex(
                    MessageDigest.getInstance("MD5")
                            .digest(value.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException(unavailable);
        }
    }

    private static FailureKind httpFailure(int status) {
        switch (status) {
            case 401:
                return FailureKind.AUTHENTICATION;
            case 403:
                return FailureKind.AUTHORIZATION;
            case 400:
            case 404:
            case 412:
                return FailureKind.VALIDATION;
            default:
                return FailureKind.PROVIDER_REJECTION;
        }
    }

    private QueryAttempt<RechargeOrderResult> decode(String order, JsonNode row) {
        if (row == null || !row.isObject()) return malformed();
        JsonNode code = field(row, "retcode");
        JsonNode identifier = field(row, "sporder_id");
        JsonNode state = field(row, "game_state");
        if (!code.isTextual()
                || code.textValue().isEmpty()
                || !absent(identifier) && !identifier.isTextual()
                || !absent(state) && !(state.isIntegralNumber() && state.canConvertToLong()))
            return malformed();
        if (!code.textValue().equals("1"))
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Feihan rejected order query");
        if (!order.equals(identifier.textValue()) || absent(state)) return malformed();
        long status = state.longValue();
        if (status == -1)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Feihan could not find the order; manual verification is required");
        if (status != 0 && status != 1 && status != 9) return malformed();
        return QueryAttempt.branch(
                "found", new RechargeOrderResult(order, status), Receipt.empty(), null);
    }

    private static boolean absent(JsonNode field) {
        return field.isNull() || field.isMissingNode();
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

    private static boolean validSecret(String value) {
        return !value.isEmpty()
                && value.getBytes(StandardCharsets.UTF_8).length <= 2048
                && !space(value.codePointAt(0))
                && !space(value.codePointBefore(value.length()));
    }

    private QueryAttempt<RechargeOrderResult> malformed() {
        return failed(
                "invalidResponse",
                FailureKind.PROTOCOL,
                "Feihan returned an invalid order response");
    }

    private QueryAttempt<RechargeOrderResult> credentialFailure() {
        return failed(
                "defect",
                FailureKind.AUTHENTICATION,
                "Feihan credentials are unavailable or invalid");
    }

    private QueryAttempt<RechargeOrderResult> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new RechargeOrderResult("", 0),
                Receipt.empty(),
                new Failure(kind, "feihan", "queryRechargeOrder", message));
    }

    private QueryAttempt<RechargeOrderResult> retry(
            FailureKind kind, Duration delay, String message) {
        return QueryAttempt.retry(
                new Failure(kind, "feihan", "queryRechargeOrder", message), delay);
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
