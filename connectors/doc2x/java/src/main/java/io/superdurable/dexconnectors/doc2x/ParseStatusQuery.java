// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.doc2x;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class ParseStatusQuery implements Query<GetParseStatusInput, GetParseStatusOutput> {
    private final Doc2XClient client;
    private final QueryDefinition definition;

    ParseStatusQuery(Doc2XClient client) {
        this.client = client;
        definition = Doc2XClient.definition("getParseStatus", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GetParseStatusOutput> invoke(Call call, GetParseStatusInput input)
            throws InterruptedException {
        if (input == null
                || input.uid.isEmpty()
                || input.uid.getBytes(StandardCharsets.UTF_8).length > 256
                || isSpace(input.uid.codePointAt(0))
                || isSpace(input.uid.codePointBefore(input.uid.length()))
                || input.uid.indexOf('\r') >= 0
                || input.uid.indexOf('\n') >= 0
                || input.uid.indexOf(0) >= 0)
            return failed("defect", FailureKind.VALIDATION, "Invalid Doc2X task uid");
        String path;
        try {
            path =
                    "/api/v2/parse/status?uid="
                            + java.net.URLEncoder.encode(input.uid, "UTF-8")
                                    .replace("*", "%2A")
                                    .replace("%7E", "~");
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
        try (ProviderHttpResponse response = client.send(call, path)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status != 200)
                return failed(
                        "providerRejected",
                        status == 403
                                ? FailureKind.AUTHORIZATION
                                : status == 401
                                        ? FailureKind.AUTHENTICATION
                                        : FailureKind.PROVIDER_REJECTION,
                        "Doc2X rejected the lookup");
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
                JsonNode wire = Doc2XClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                if (wire == null) throw new IllegalArgumentException();
                if (wire.isNull()) wire = Doc2XClient.JSON.createObjectNode();
                String code = text(wire, "code");
                JsonNode data = field(wire, "data");
                if (data.isNull() || data.isMissingNode())
                    data = Doc2XClient.JSON.createObjectNode();
                String state = text(data, "status");
                JsonNode percent = field(data, "progress");
                long progress = 0;
                if (!percent.isNull() && !percent.isMissingNode()) {
                    if (!percent.isIntegralNumber() || !percent.canConvertToLong())
                        throw new IllegalArgumentException();
                    progress = percent.longValue();
                }
                if (!code.equals("success"))
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Doc2X rejected the status query");
                if (!Arrays.asList("processing", "failed", "success").contains(state)
                        || progress < 0
                        || progress > 100) throw new IllegalArgumentException();
                GetParseStatusOutput output = new GetParseStatusOutput(state, (int) progress);
                return QueryAttempt.branch("found", output, Receipt.empty(), null);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (Doc2XClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<GetParseStatusOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GetParseStatusOutput("", 0),
                Receipt.empty(),
                new Failure(kind, "doc2x", "getParseStatus", message));
    }

    private QueryAttempt<GetParseStatusOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "doc2x", "getParseStatus", "Doc2X request failed"), delay);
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
