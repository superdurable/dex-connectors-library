// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.math.*;
import java.nio.charset.StandardCharsets;
import java.time.OffsetDateTime;

final class StatementBindings {
    private static final int MAX_BYTES = 16 << 20;

    private StatementBindings() {}

    static ObjectNode encode(SubmitStatementInput input) {
        String sql = input == null ? null : input.statement;
        if (sql == null
                || sql.codePoints()
                        .allMatch(c -> Character.isSpaceChar(c) || Character.isWhitespace(c)))
            throw new IllegalArgumentException("statement is required");
        if (utf8Bytes(sql) > 1 << 20)
            throw new IllegalArgumentException("statement exceeds 1048576 bytes");
        if (input.parameters.size() > 10000)
            throw new IllegalArgumentException("statement cannot bind more than 10000 parameters");
        if (placeholders(sql) != input.parameters.size())
            throw new IllegalArgumentException(
                    "statement placeholder count differs from bound parameter count");
        ObjectNode bindings = SnowflakeClient.JSON.createObjectNode();
        long bytes = 0;
        for (int i = 0; i < input.parameters.size(); i++) {
            ObjectNode binding = encodeValue(input.parameters.get(i));
            JsonNode value = binding.required("value");
            if (value.isTextual()) bytes += utf8Bytes(value.textValue());
            if (bytes > MAX_BYTES)
                throw new IllegalArgumentException("parameters exceed 16777216 bytes combined");
            bindings.set(Integer.toString(i + 1), binding);
        }
        return bindings;
    }

    private static int utf8Bytes(String text) {
        if (text.indexOf(0) >= 0 || !StandardCharsets.UTF_8.newEncoder().canEncode(text))
            throw new IllegalArgumentException(
                    "SQL text and string parameters must be valid UTF-8 without NUL characters");
        return text.getBytes(StandardCharsets.UTF_8).length;
    }

    private static int placeholders(String sql) {
        int count = 0;
        for (int i = 0; i < sql.length(); i++) {
            char current = sql.charAt(i);
            if (current == '?') count++;
            else if (current == '\'' || current == '"') i = quotedEnd(sql, i, current);
            else if (sql.startsWith("$$", i) || sql.startsWith("/*", i)) {
                int end = sql.indexOf(current == '$' ? "$$" : "*/", i + 2);
                if (end < 0)
                    throw new IllegalArgumentException("unterminated SQL string or comment");
                i = end + 1;
            } else if (sql.startsWith("--", i) || sql.startsWith("//", i)) {
                i = sql.indexOf('\n', i + 2);
                if (i < 0) break;
            }
        }
        return count;
    }

    private static int quotedEnd(String sql, int start, char quote) {
        for (int i = start + 1; i < sql.length(); i++) {
            char current = sql.charAt(i);
            if (quote == '\'' && current == '\\') i++;
            else if (current == quote) {
                if (i + 1 == sql.length() || sql.charAt(i + 1) != quote) return i;
                i++;
            }
        }
        throw new IllegalArgumentException("unterminated quoted SQL text");
    }

    private static ObjectNode encodeValue(Object value) {
        if (value == null) return binding("TEXT", null);
        if (value instanceof String) return binding("TEXT", (String) value);
        if (value instanceof Boolean) return binding("BOOLEAN", value.toString());
        if (value instanceof Byte
                || value instanceof Short
                || value instanceof Integer
                || value instanceof Long
                || value instanceof BigInteger) return binding("FIXED", value.toString());
        if (value instanceof BigDecimal) return binding("TEXT", value.toString());
        if (value instanceof Double || value instanceof Float) {
            double number = ((Number) value).doubleValue();
            if (!Double.isFinite(number))
                throw new IllegalArgumentException("floating-point parameter must be finite");
            if (number == 0)
                return binding("REAL", Double.doubleToRawLongBits(number) < 0 ? "-0" : "0");
            BigDecimal decimal = new BigDecimal(value.toString()).stripTrailingZeros();
            int exponent = decimal.precision() - decimal.scale() - 1;
            String formatted =
                    exponent >= 6 || exponent < -4
                            ? decimal.movePointLeft(exponent).toPlainString()
                                    + String.format(java.util.Locale.ROOT, "e%+03d", exponent)
                            : decimal.toPlainString();
            return binding("REAL", formatted);
        }
        if (value instanceof byte[]) {
            byte[] bytes = (byte[]) value;
            if (bytes.length > MAX_BYTES / 2)
                throw new IllegalArgumentException("binary binding exceeds parameter byte limit");
            StringBuilder hex = new StringBuilder(bytes.length * 2);
            for (byte item : bytes)
                hex.append(Character.forDigit((item & 255) >>> 4, 16))
                        .append(Character.forDigit(item & 15, 16));
            return binding("BINARY", hex.toString());
        }
        if (value instanceof OffsetDateTime) {
            OffsetDateTime time = (OffsetDateTime) value;
            if (time.getYear() < 1678 || time.getYear() > 2261)
                throw new IllegalArgumentException("timestamp year must be between 1678 and 2261");
            long nanos = time.toEpochSecond() * 1000000000L + time.getNano();
            return binding(
                    "TIMESTAMP_TZ", nanos + " " + (1440 + time.getOffset().getTotalSeconds() / 60));
        }
        if (value instanceof JsonNode) return binding("TEXT", value.toString());
        throw new IllegalArgumentException("unsupported SQL binding type");
    }

    private static ObjectNode binding(String type, String value) {
        return SnowflakeClient.JSON.createObjectNode().put("type", type).put("value", value);
    }
}
