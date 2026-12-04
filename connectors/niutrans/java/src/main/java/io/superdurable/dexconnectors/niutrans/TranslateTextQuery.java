// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.niutrans;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.regex.Pattern;

final class TranslateTextQuery implements Query<TranslateTextInput, TranslateTextOutput> {
    private static final Pattern LANGUAGE = Pattern.compile("[A-Za-z][A-Za-z-]{1,11}");
    private final NiuTransClient client;
    private static final QueryDefinition DEFINITION =
            NiuTransClient.definition("translateText", QueryDefinition.class);

    TranslateTextQuery(NiuTransClient client) {
        this.client = client;
    }

    public QueryDefinition definition() {
        return DEFINITION;
    }

    public QueryAttempt<TranslateTextOutput> invoke(Call call, TranslateTextInput input)
            throws InterruptedException {
        if (input == null
                || !StandardCharsets.UTF_8.newEncoder().canEncode(input.text)
                || input.text.codePoints().allMatch(TranslateTextQuery::space)
                || input.text.codePointCount(0, input.text.length()) > 1000
                || !LANGUAGE.matcher(input.from).matches()
                || !LANGUAGE.matcher(input.to).matches()
                || input.from.equals(input.to))
            return failed("defect", FailureKind.VALIDATION, "Invalid text or language selection");
        Map<String, List<String>> form = new TreeMap<>();
        SecretString credentials;
        try {
            credentials = client.resolveToken(call);
        } catch (IOException | RuntimeException unavailable) {
            return credentialFailure();
        }
        if (credentials == null || !validKey(credentials.reveal())) return credentialFailure();
        put(form, "apikey", credentials.reveal());
        put(form, "from", input.from);
        put(form, "to", input.to);
        put(form, "src_text", input.text);
        try (ProviderHttpResponse reply = client.postForm("/NiuTransServer/translation", form)) {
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
                        (status == 401 || status == 403)
                                ? FailureKind.AUTHENTICATION
                                : status == 400
                                        ? FailureKind.VALIDATION
                                        : FailureKind.PROVIDER_REJECTION,
                        "Provider rejected translation");
            try {
                String json = new String(bytes, StandardCharsets.UTF_8);
                JsonNode row = NiuTransClient.JSON.readTree(json);
                if (row == null || !row.isObject()) return malformed();
                JsonNode code = field(row, "error_code"), translated = field(row, "tgt_text");
                if (!(code.isMissingNode() || code.isNull() || code.isTextual())
                        || !(translated.isMissingNode()
                                || translated.isNull()
                                || translated.isTextual())) return malformed();
                String error = code.asText("");
                if (error.equals("10001")) return retry(FailureKind.RATE_LIMIT, Duration.ZERO);
                if (error.equals("13008")) return retry(FailureKind.AVAILABILITY, Duration.ZERO);
                if (!error.isEmpty())
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "NiuTrans rejected translation");
                if (!translated.isTextual()
                        || translated.textValue().isEmpty()
                        || translated.textValue().getBytes(StandardCharsets.UTF_8).length
                                > client.byteLimit()) return malformed();
                return QueryAttempt.branch(
                        "translated",
                        new TranslateTextOutput(translated.textValue()),
                        Receipt.empty(),
                        null);
            } catch (IOException malformed) {
                return malformed();
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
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
                && key.length() <= 512
                && key.chars().allMatch(c -> c >= 0x21 && c <= 0x7e);
    }

    private QueryAttempt<TranslateTextOutput> malformed() {
        return failed(
                "invalidResponse",
                FailureKind.PROTOCOL,
                "Provider returned invalid translation data");
    }

    private QueryAttempt<TranslateTextOutput> credentialFailure() {
        return failed("defect", FailureKind.AUTHENTICATION, "Translation credentials unavailable");
    }

    private QueryAttempt<TranslateTextOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new TranslateTextOutput(""),
                Receipt.empty(),
                new Failure(kind, "niutrans", "translateText", message));
    }

    private QueryAttempt<TranslateTextOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(
                        kind, "niutrans", "translateText", "Translation request must be retried"),
                delay);
    }
}
