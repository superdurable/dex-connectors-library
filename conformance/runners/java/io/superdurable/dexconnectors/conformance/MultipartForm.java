// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.conformance;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;

import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;

/** Compare an ordered multipart form with the binary parts recorded by Go. */
public final class MultipartForm {
    private MultipartForm() {}

    private static final Pattern BOUNDARY =
            Pattern.compile(
                    "(?i)multipart/(?:form-data|related)\\s*;\\s*boundary\\s*=\\s*(?:\"([^\"]+)\"|([^;\\s]+))");

    /** Verify the headers and bytes of each part, including the closing form delimiter. */
    public static void assertParts(String contentType, byte[] bytes, JsonNode parts) {
        assertParts("multipart/form-data", contentType, bytes, parts);
    }

    /** Verify the recorded multipart subtype and all ordered binary parts. */
    public static void assertParts(String expectedMediaType, String contentType, byte[] bytes, JsonNode parts) {
        assertEquals(expectedMediaType, contentType.split(";", 2)[0].trim().toLowerCase(Locale.ROOT));
        assertTrue(parts.isArray(), "expected ordered form parts");
        Matcher match = BOUNDARY.matcher(contentType);
        assertTrue(match.matches(), "missing multipart form boundary");
        String delimiter = "--" + (match.group(1) == null ? match.group(2) : match.group(1));
        String wire = new String(bytes, StandardCharsets.ISO_8859_1);
        int position = 0;
        for (JsonNode part : parts) {
            assertTrue(wire.startsWith(delimiter + "\r\n", position), "missing form part");
            position += delimiter.length() + 2;
            int end = wire.indexOf("\r\n\r\n", position);
            assertTrue(end >= position, "missing part headers");
            Map<String, List<String>> actual = new TreeMap<>(String.CASE_INSENSITIVE_ORDER);
            for (String line : wire.substring(position, end).split("\r\n")) {
                int colon = line.indexOf(':');
                assertTrue(colon > 0, "invalid part header");
                actual.computeIfAbsent(line.substring(0, colon), ignored -> new ArrayList<>())
                        .add(line.substring(colon + 1).trim());
            }
            JsonNode headers = part.required("headers");
            assertEquals(headers.size(), actual.size(), "part header count");
            headers.fields()
                    .forEachRemaining(entry -> {
                        List<String> values = new ArrayList<>();
                        entry.getValue().forEach(value -> values.add(value.textValue()));
                        assertEquals(values, actual.get(entry.getKey()), "part header differs");
                    });
            String expected =
                    new String(
                            Base64.getDecoder().decode(part.required("bodyBase64").textValue()),
                            StandardCharsets.ISO_8859_1);
            position = end + 4;
            assertTrue(wire.startsWith(expected + "\r\n", position), "part payload differs");
            position += expected.length() + 2;
        }
        String closing = delimiter + "--";
        assertTrue(
                wire.substring(position).equals(closing + "\r\n")
                        || wire.substring(position).equals(closing),
                "invalid closing delimiter");
    }
}
