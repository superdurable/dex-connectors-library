// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youdao;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.*;
import java.util.*;
import java.util.function.Supplier;
import java.util.regex.Pattern;

final class TranslateTextQuery implements Query<TranslateTextInput, TextTranslation> {
    private static final Pattern LANGUAGE = Pattern.compile("[a-zA-Z-]{1,24}");
    private final YoudaoClient client;
    private static final QueryDefinition DEFINITION =
            YoudaoClient.definition("translateText", QueryDefinition.class);
    private final Clock clock;
    private final Supplier<byte[]> saltSource;

    TranslateTextQuery(YoudaoClient client) {
        this(client, Clock.systemUTC(), TranslateTextQuery::newSalt);
    }

    TranslateTextQuery(YoudaoClient client, Clock clock, Supplier<byte[]> saltSource) {
        this.client = client;
        this.clock = clock;
        this.saltSource = saltSource;
    }

    private static final SecureRandom RANDOM = new SecureRandom();

    private static byte[] newSalt() {
        byte[] bytes = new byte[16];
        RANDOM.nextBytes(bytes);
        return bytes;
    }

    public QueryDefinition definition() {
        return DEFINITION;
    }

    public QueryAttempt<TextTranslation> invoke(Call call, TranslateTextInput input)
            throws InterruptedException {
        if (input == null
                || !StandardCharsets.UTF_8.newEncoder().canEncode(input.text)
                || input.text.codePoints().allMatch(TranslateTextQuery::space)
                || input.text.codePointCount(0, input.text.length()) > 5000
                || !LANGUAGE.matcher(input.sourceLanguage).matches()
                || !LANGUAGE.matcher(input.targetLanguage).matches()
                || input.targetLanguage.equals("auto"))
            return failed("defect", FailureKind.VALIDATION, "Invalid text or language selection");
        Map<String, List<String>> form = new TreeMap<>();
        Credentials credentials;
        try {
            credentials = client.resolveCredentials(call);
        } catch (IOException | RuntimeException unavailable) {
            return credentialFailure();
        }
        if (credentials == null
                || !validKey(credentials.appKey)
                || credentials.appSecret.reveal().isEmpty()) return credentialFailure();
        byte[] saltBytes;
        try {
            saltBytes = saltSource.get();
        } catch (RuntimeException unavailable) {
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
        if (saltBytes == null || saltBytes.length != 16)
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        String salt = hex(saltBytes), time = Long.toString(clock.instant().getEpochSecond());
        put(form, "appKey", credentials.appKey);
        put(form, "curtime", time);
        put(form, "from", input.sourceLanguage);
        put(form, "q", input.text);
        put(form, "salt", salt);
        put(form, "signType", "v3");
        put(form, "to", input.targetLanguage);
        put(form, "sign", signature(credentials, input.text, salt, time));
        try (ProviderHttpResponse reply = client.postForm("/api", form)) {
            int status = reply.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            reply.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            byte[] bytes;
            try {
                bytes = reply.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException large) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Translation response exceeded the configured limit");
            }
            if (status != 200)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Provider rejected translation");
            try {
                String json =
                        StandardCharsets.UTF_8
                                .newDecoder()
                                .decode(ByteBuffer.wrap(bytes))
                                .toString();
                JsonNode row = YoudaoClient.JSON.readTree(json);
                if (row == null || !row.isObject()) return malformed();
                JsonNode code = field(row, "errorCode"), translations = field(row, "translation");
                if (!code.isTextual() || code.textValue().isEmpty()) return malformed();
                List<String> values = new ArrayList<>();
                if (!translations.isNull() && !translations.isMissingNode()) {
                    if (!translations.isArray()) return malformed();
                    for (JsonNode value : translations) {
                        if (!value.isTextual() && !value.isNull()) return malformed();
                        values.add(value.isNull() ? "" : value.textValue());
                    }
                }
                switch (code.textValue()) {
                    case "0":
                        if (values.isEmpty()
                                || values.size() > 10
                                || values.stream()
                                        .anyMatch(v ->
                                                v.isEmpty()
                                                        || v.getBytes(StandardCharsets.UTF_8).length
                                                                > 65536)) return malformed();
                        return QueryAttempt.branch(
                                "translated",
                                new TextTranslation(
                                        values, input.sourceLanguage, input.targetLanguage),
                                Receipt.empty(),
                                null);
                    case "411":
                    case "412":
                        return retry(FailureKind.RATE_LIMIT, delay);
                    case "302":
                    case "303":
                    case "304":
                        return retry(FailureKind.AVAILABILITY, delay);
                    case "108":
                    case "111":
                    case "202":
                    case "203":
                    case "206":
                    case "401":
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHENTICATION,
                                "Youdao rejected credentials or account");
                    default:
                        return failed(
                                "providerRejected",
                                FailureKind.PROVIDER_REJECTION,
                                "Youdao rejected translation");
                }
            } catch (IOException malformed) {
                return malformed();
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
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
                && key.length() <= 256
                && key.chars().allMatch(c -> c >= 0x21 && c <= 0x7e);
    }

    private QueryAttempt<TextTranslation> malformed() {
        return failed(
                "invalidResponse",
                FailureKind.PROTOCOL,
                "Provider returned invalid translation data");
    }

    private QueryAttempt<TextTranslation> credentialFailure() {
        return failed("defect", FailureKind.AUTHENTICATION, "Translation credentials unavailable");
    }

    private QueryAttempt<TextTranslation> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new TextTranslation(Collections.emptyList(), "", ""),
                Receipt.empty(),
                new Failure(kind, "youdao", "translateText", message));
    }

    private QueryAttempt<TextTranslation> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "youdao", "translateText", "Translation request must be retried"),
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

    private static String signature(
            Credentials credentials, String text, String salt, String time) {
        int count = text.codePointCount(0, text.length());
        String selected =
                count > 20
                        ? text.substring(0, text.offsetByCodePoints(0, 10))
                                + count
                                + text.substring(text.offsetByCodePoints(text.length(), -10))
                        : text;
        try {
            MessageDigest sha = MessageDigest.getInstance("SHA-256");
            return hex(
                    sha.digest(
                            (credentials.appKey
                                            + selected
                                            + salt
                                            + time
                                            + credentials.appSecret.reveal())
                                    .getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException(unavailable);
        }
    }
}
