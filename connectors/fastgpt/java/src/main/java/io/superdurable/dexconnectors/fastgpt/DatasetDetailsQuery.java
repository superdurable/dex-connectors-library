// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fastgpt;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class DatasetDetailsQuery implements Query<GetDatasetDetailsInput, GetDatasetDetailsOutput> {
    private final FastGPTClient client;
    private final QueryDefinition definition;

    DatasetDetailsQuery(FastGPTClient client) {
        this.client = client;
        definition = FastGPTClient.definition("getDatasetDetails", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GetDatasetDetailsOutput> invoke(Call call, GetDatasetDetailsInput input)
            throws InterruptedException {
        String apiKey;
        try {
            apiKey = client.resolveKey(call);
        } catch (IOException invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
        }
        if (input == null
                || input.id.isEmpty()
                || input.id.getBytes(StandardCharsets.UTF_8).length > 128
                || isSpace(input.id.codePointAt(0))
                || isSpace(input.id.codePointBefore(input.id.length()))
                || input.id.chars().anyMatch(ch -> "/?#&".indexOf(ch) >= 0))
            return failed("defect", FailureKind.VALIDATION, "Invalid knowledge base ID");
        String path;
        try {
            path =
                    "/api/core/dataset/detail?id="
                            + java.net.URLEncoder.encode(input.id, "UTF-8")
                                    .replace("*", "%2A")
                                    .replace("%7E", "~");
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
        try (ProviderHttpResponse response = client.send(apiKey, path)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Response exceeded configured limit");
            }
            if (status != 200)
                return failed(
                        "providerRejected",
                        status == 403
                                ? FailureKind.AUTHORIZATION
                                : status == 401
                                        ? FailureKind.AUTHENTICATION
                                        : FailureKind.PROVIDER_REJECTION,
                        "FastGPT rejected the lookup");
            try {
                JsonNode wire =
                        FastGPTClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                if (wire == null) throw new IllegalArgumentException();
                if (wire.isNull()) wire = FastGPTClient.JSON.createObjectNode();
                long code = integer(wire, "code");
                JsonNode data = field(wire, "data");
                if (data.isMissingNode() || data.isNull())
                    data = FastGPTClient.JSON.createObjectNode();
                String id = text(data, "_id"),
                        name = text(data, "name"),
                        type = text(data, "type"),
                        state = text(data, "status");
                if (code == 429) return retry(FailureKind.RATE_LIMIT, delay);
                if (code >= 500) return retry(FailureKind.AVAILABILITY, delay);
                if (code != 200)
                    return failed(
                            "providerRejected",
                            code == 401
                                    ? FailureKind.AUTHENTICATION
                                    : code == 403
                                            ? FailureKind.AUTHORIZATION
                                            : FailureKind.PROVIDER_REJECTION,
                            "FastGPT rejected the lookup");
                if (!input.id.equals(id)
                        || !validText(name, 512)
                        || !validText(type, 128)
                        || !validText(state, 128)) throw new IllegalArgumentException();
                GetDatasetDetailsOutput output = new GetDatasetDetailsOutput(id, name, type, state);
                return QueryAttempt.branch("found", output, Receipt.empty(), null);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (FastGPTClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<GetDatasetDetailsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GetDatasetDetailsOutput("", "", "", ""),
                Receipt.empty(),
                new Failure(kind, "fastgpt", "getDatasetDetails", message));
    }

    private QueryAttempt<GetDatasetDetailsOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "fastgpt", "getDatasetDetails", "FastGPT request failed"), delay);
    }

    private static boolean validText(String value, int limit) {
        return !value.isEmpty() && value.getBytes(StandardCharsets.UTF_8).length <= limit;
    }

    private static long integer(JsonNode record, String key) {
        JsonNode value = field(record, key);
        if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException();
        return value.longValue();
    }

    private static boolean isSpace(int codePoint) {
        return codePoint == 0x85
                || codePoint >= 9 && codePoint <= 13
                || Character.isSpaceChar(codePoint);
    }

    private static JsonNode field(JsonNode wire, String key) {
        JsonNode result = com.fasterxml.jackson.databind.node.MissingNode.getInstance();
        if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
        Iterator<Map.Entry<String, JsonNode>> fields = wire.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> entry = fields.next();
            if (entry.getKey().equalsIgnoreCase(key)) result = entry.getValue();
        }
        return result;
    }

    private static String text(JsonNode wire, String key) {
        JsonNode value = field(wire, key);
        if (value.isMissingNode() || value.isNull()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException();
        return value.textValue();
    }
}
