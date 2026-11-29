// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gugudata;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class TextSegmentationQuery implements Query<SegmentTextInput, SegmentTextOutput> {
    private final GuGuDataClient client;
    private final QueryDefinition definition;

    TextSegmentationQuery(GuGuDataClient client) {
        this.client = client;
        definition = GuGuDataClient.definition("segmentText", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<SegmentTextOutput> invoke(Call call, SegmentTextInput input)
            throws InterruptedException {
        if (input == null
                || input.text.length() > 2000
                || input.text.codePoints().anyMatch(ch -> ch >= 0xD800 && ch <= 0xDFFF)
                || input.text.codePoints().allMatch(TextSegmentationQuery::isSpace))
            return failed("defect", FailureKind.VALIDATION, "Invalid segmentation text");
        String path;
        try {
            path =
                    "/text/segment?text="
                            + java.net.URLEncoder.encode(input.text, "UTF-8")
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
                        "GuGuData rejected the lookup");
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
                        GuGuDataClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                if (wire == null) throw new IllegalArgumentException();
                if (wire.isNull()) wire = GuGuDataClient.JSON.createObjectNode();
                long code = integer(field(wire, "DataStatus"), "StatusCode");
                JsonNode data = field(wire, "Data");
                boolean missing = data.isMissingNode() || data.isNull();
                String segmented = missing ? "" : text(data, "SegmentaryText");
                if (code != 100)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "GuGuData rejected segmentation");
                if (missing) throw new IllegalArgumentException();
                SegmentTextOutput output = new SegmentTextOutput(segmented);
                return QueryAttempt.branch("segmented", output, Receipt.empty(), null);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (GuGuDataClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<SegmentTextOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new SegmentTextOutput(""),
                Receipt.empty(),
                new Failure(kind, "gugudata", "segmentText", message));
    }

    private QueryAttempt<SegmentTextOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "gugudata", "segmentText", "GuGuData request failed"), delay);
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
