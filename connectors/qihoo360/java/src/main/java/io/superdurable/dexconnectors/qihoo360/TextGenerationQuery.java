// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qihoo360;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class TextGenerationQuery implements Query<GenerateTextInput, GenerateTextOutput> {
    private final Qihoo360Client client;
    private final QueryDefinition definition;

    TextGenerationQuery(Qihoo360Client client) {
        this.client = client;
        definition = Qihoo360Client.definition("generateText", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GenerateTextOutput> invoke(Call call, GenerateTextInput input)
            throws InterruptedException {
        if (input == null
                || input.prompt.codePoints().allMatch(TextGenerationQuery::isBlankCharacter)
                || input.prompt.getBytes(StandardCharsets.UTF_8).length > 65536
                || input.maxOutputTokens < 0
                || input.maxOutputTokens > 4096)
            return failed("defect", FailureKind.VALIDATION, "Invalid prompt or output token limit");
        try (ProviderHttpResponse response = client.send(call, input)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status != 200)
                return failed(
                        "providerRejected",
                        status == 401
                                ? FailureKind.AUTHENTICATION
                                : status == 403
                                        ? FailureKind.AUTHORIZATION
                                        : FailureKind.PROVIDER_REJECTION,
                        "Provider rejected text generation request");
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Response exceeded configured limit");
            }
            try {
                JsonNode wire =
                        Qihoo360Client.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
                return decodeResponse(wire, delay);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (Qihoo360Client.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<GenerateTextOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GenerateTextOutput("", "", "", "", null),
                Receipt.empty(),
                new Failure(kind, "qihoo360", "generateText", message));
    }

    private QueryAttempt<GenerateTextOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "qihoo360", "generateText", "Qihoo360 request failed"), delay);
    }

    private static boolean isBlankCharacter(int code) {
        return code == 0x85 || Character.isSpaceChar(code) || (code >= 9 && code <= 13);
    }

    private static JsonNode field(JsonNode object, String name) {
        if (object == null) return null;
        if (!object.isObject()) throw new IllegalArgumentException();
        JsonNode value = null;
        Iterator<Map.Entry<String, JsonNode>> fields = object.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> entry = fields.next();
            if (entry.getKey().equalsIgnoreCase(name)) value = entry.getValue();
        }
        return value == null || value.isNull() ? null : value;
    }

    private static String text(JsonNode object, String name) {
        JsonNode value = field(object, name);
        if (value == null) return "";
        if (!value.isTextual()) throw new IllegalArgumentException();
        return value.textValue();
    }

    private QueryAttempt<GenerateTextOutput> decodeResponse(JsonNode wire, Duration delay) {
        JsonNode code = field(wire, "code");
        if (code != null
                && code.isIntegralNumber()
                && code.canConvertToLong()
                && code.longValue() != 0) {
            long value = code.longValue();
            if (value == 1003) return retry(FailureKind.AVAILABILITY, delay);
            if (value == 1005 || value == 10133) return retry(FailureKind.RATE_LIMIT, delay);
            return failed(
                    "providerRejected",
                    value == 1002 ? FailureKind.AUTHENTICATION : FailureKind.PROVIDER_REJECTION,
                    "Provider rejected the request");
        }
        String id = text(wire, "id"), model = text(wire, "model");
        JsonNode choices = field(wire, "choices");
        if (id.isEmpty()
                || model.isEmpty()
                || choices == null
                || !choices.isArray()
                || choices.size() != 1) throw new IllegalArgumentException();
        JsonNode choice = choices.get(0), message = field(choice, "message");
        if (!"assistant".equals(text(message, "role")) || field(message, "tool_calls") != null)
            throw new IllegalArgumentException();
        String content = text(message, "content"), finish = text(choice, "finish_reason");
        JsonNode usage = field(wire, "usage");
        GenerateTextOutput result =
                new GenerateTextOutput(
                        content,
                        model,
                        id,
                        finish,
                        new TokenUsage(
                                tokenCount(usage, "prompt_tokens"),
                                tokenCount(usage, "completion_tokens"),
                                tokenCount(usage, "total_tokens")));
        switch (finish) {
            case "":
            case "stop":
                if (content.isEmpty()) throw new IllegalArgumentException();
                return QueryAttempt.branch("generated", result, Receipt.empty(), null);
            case "length":
                return QueryAttempt.branch("truncated", result, Receipt.empty(), null);
            case "sensitive":
            case "content_filter":
                return QueryAttempt.branch(
                        "blocked",
                        result,
                        Receipt.empty(),
                        new Failure(
                                FailureKind.PROVIDER_REJECTION,
                                "qihoo360",
                                "generateText",
                                "Provider blocked the text response"));
            default:
                throw new IllegalArgumentException();
        }
    }

    private static long tokenCount(JsonNode usage, String name) {
        JsonNode value = field(usage, name);
        if (value == null) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException();
        return value.longValue();
    }
}
