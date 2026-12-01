// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.github.GitHubClient.RequestFailure;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.time.DateTimeException;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.regex.Pattern;

final class GitHubJson {
    private static final Pattern OUTER_SPACE = Pattern.compile("(?U)^\\s+|\\s+$");
    private final Receipt receipt;

    GitHubJson(Receipt receipt) {
        this.receipt = receipt;
    }

    String text(JsonNode value, String field) throws RequestFailure {
        JsonNode entry = value.path(field);
        if (entry.isMissingNode() || entry.isNull()) return "";
        if (!entry.isTextual()) throw RequestFailure.malformed(receipt);
        return entry.textValue();
    }

    long integer(JsonNode value, String field) throws RequestFailure {
        JsonNode entry = value.path(field);
        if (entry.isMissingNode() || entry.isNull()) return 0;
        if (!entry.isIntegralNumber() || !entry.canConvertToLong()) throw RequestFailure.malformed(receipt);
        return entry.longValue();
    }

    boolean bool(JsonNode value, String field) throws RequestFailure {
        JsonNode entry = value.path(field);
        if (entry.isMissingNode() || entry.isNull()) return false;
        if (!entry.isBoolean()) throw RequestFailure.malformed(receipt);
        return entry.booleanValue();
    }

    JsonNode object(JsonNode value) throws RequestFailure {
        if (value.isMissingNode() || value.isNull()) return GitHubClient.JSON.createObjectNode();
        if (!value.isObject()) throw RequestFailure.malformed(receipt);
        return value;
    }

    Iterable<JsonNode> rows(JsonNode value, boolean nullable) throws RequestFailure {
        if (nullable && value.isNull()) return Collections.emptyList();
        if (!value.isArray()) throw RequestFailure.malformed(receipt);
        return value;
    }

    Rfc3339NanoTimestamp timestamp(JsonNode value, String field, boolean utc) throws RequestFailure {
        JsonNode entry = value.path(field);
        if (entry.isMissingNode() || entry.isNull()) return null;
        try {
            Rfc3339NanoTimestamp time = Rfc3339NanoTimestamp.fromWire(text(value, field));
            return utc ? Rfc3339NanoTimestamp.fromInstant(instant(time)) : time;
        } catch (IllegalArgumentException | DateTimeException invalid) {
            throw RequestFailure.malformed(receipt);
        }
    }

    static Instant instant(Rfc3339NanoTimestamp timestamp) {
        String wire = timestamp.toWire();
        if (wire.endsWith("Z")) return Instant.parse(wire);
        int offset = wire.length() - 6;
        int hours = Integer.parseInt(wire.substring(offset + 1, offset + 3));
        int minutes = Integer.parseInt(wire.substring(offset + 4));
        int seconds = (wire.charAt(offset) == '-' ? -1 : 1) * (hours * 60 + minutes) * 60;
        return LocalDateTime.parse(wire.substring(0, offset)).toInstant(ZoneOffset.UTC).minusSeconds(seconds);
    }

    List<String> strings(JsonNode array, int maximumCount, int maximumBytes) throws RequestFailure {
        List<String> output = new ArrayList<>();
        if (array.isMissingNode()) return output;
        int count = 0;
        for (JsonNode value : rows(array, true)) {
            if (!value.isNull() && !value.isTextual()) throw RequestFailure.malformed(receipt);
            if (count++ < maximumCount) {
                String bounded = bounded(value.asText(""), maximumBytes);
                if (!bounded.isEmpty()) output.add(bounded);
            }
        }
        return output;
    }

    static String trim(String text) {
        return OUTER_SPACE.matcher(text).replaceAll("");
    }

    static String bounded(String text, int maximumBytes) {
        byte[] bytes = trim(text).getBytes(StandardCharsets.UTF_8);
        int end = Math.min(bytes.length, maximumBytes);
        while (end > 0 && end < bytes.length && (bytes[end] & 0xc0) == 0x80) end--;
        return new String(bytes, 0, end, StandardCharsets.UTF_8);
    }

    static String safeUrl(String input) {
        try {
            URI url = URI.create(bounded(input, 2048).replace(" ", "%20"));
            if (url.getHost() != null && url.getUserInfo() == null
                    && ("https".equalsIgnoreCase(url.getScheme()) || "http".equalsIgnoreCase(url.getScheme())))
                return url.toASCIIString();
        } catch (IllegalArgumentException invalid) {
            // Malformed provider links are omitted.
        }
        return "";
    }
}
