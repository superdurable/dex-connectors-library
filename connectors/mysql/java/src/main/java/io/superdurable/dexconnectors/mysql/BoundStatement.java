// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mysql;

import com.fasterxml.jackson.databind.JsonNode;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.sql.PreparedStatement;
import java.sql.SQLException;
import java.sql.Types;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

final class BoundStatement {
    private static final Set<String> READ_KEYWORDS = new HashSet<>(Arrays.asList(
            "SELECT", "WITH", "TABLE", "VALUES", "SHOW", "EXPLAIN", "DESCRIBE", "DESC"));
    private static final Set<String> WRITE_KEYWORDS = new HashSet<>(Arrays.asList(
            "INSERT", "UPDATE", "DELETE", "REPLACE", "WITH"));
    final String sql;
    private final List<JsonNode> values;

    BoundStatement(String sql, List<JsonNode> values, boolean write) {
        if (sql == null || sql.indexOf(0) >= 0 || utf8Length(sql) > 1 << 20
                || !(write ? WRITE_KEYWORDS : READ_KEYWORDS).contains(leadingKeyword(sql))) {
            throw new IllegalArgumentException("MySQL requires one supported SQL statement of at most 1 MiB");
        }
        if (values.size() > 65535) {
            throw new IllegalArgumentException("MySQL supports at most 65535 bind values");
        }
        long bytes = 0;
        for (JsonNode value : values) {
            bytes += parameterSize(value);
            if (bytes > 16 << 20) throw new IllegalArgumentException("MySQL bind values exceed 16 MiB");
        }
        this.sql = sql;
        this.values = values;
    }

    void bind(PreparedStatement statement) throws SQLException {
        int count = statement.getParameterMetaData().getParameterCount();
        if (values.size() != count) {
            throw new IllegalArgumentException("MySQL statement uses " + count
                    + " placeholders but " + values.size() + " values were bound");
        }
        for (int index = 0; index < count; index++) {
            JsonNode value = values.get(index);
            int position = index + 1;
            if (value == null || value.isNull()) {
                statement.setNull(position, Types.NULL);
            } else if (value.isBinary()) {
                statement.setBytes(position, binary(value));
            } else if (value.isBoolean()) {
                statement.setBoolean(position, value.booleanValue());
            } else if (value.isIntegralNumber() && value.canConvertToLong()) {
                statement.setLong(position, value.longValue());
            } else if (value.isDouble() || value.isFloat()) {
                statement.setDouble(position, value.doubleValue());
            } else {
                statement.setString(position, value.isTextual() ? value.textValue() : value.toString());
            }
        }
    }

    static String leadingKeyword(String sql) {
        int start = 0;
        while (start < sql.length()) {
            char character = sql.charAt(start);
            if (Character.isWhitespace(character) || Character.isSpaceChar(character) || character == '(') {
                start++;
            } else if (sql.startsWith("/*!", start) || sql.startsWith("/*M!", start)) {
                return "";
            } else if (sql.startsWith("/*", start)) {
                int end = sql.indexOf("*/", start + 2);
                if (end < 0) return "";
                start = end + 2;
            } else if (character == '#' || isDashComment(sql, start)) {
                int end = sql.indexOf('\n', start + 1);
                if (end < 0) return "";
                start = end + 1;
            } else {
                int end = start;
                while (end < sql.length() && (Character.isLetter(sql.charAt(end)) || sql.charAt(end) == '_')) end++;
                return sql.substring(start, end).toUpperCase(Locale.ROOT);
            }
        }
        return "";
    }

    private static boolean isDashComment(String sql, int offset) {
        if (!sql.startsWith("--", offset)) return false;
        if (sql.length() == offset + 2) return true;
        char next = sql.charAt(offset + 2);
        return Character.isWhitespace(next) || Character.isISOControl(next);
    }

    private static int parameterSize(JsonNode value) {
        if (value == null || value.isNull()) return 0;
        if (value.isBinary()) return binary(value).length;
        if (value.isBoolean()) return 1;
        if (value.isDouble() || value.isFloat()) {
            if (!Double.isFinite(value.doubleValue())) {
                throw new IllegalArgumentException("MySQL cannot bind NaN or Infinity");
            }
            return Long.BYTES;
        }
        if (value.isIntegralNumber() && value.canConvertToLong()) return Long.BYTES;
        return utf8Length(value.isTextual() ? value.textValue() : value.toString());
    }

    private static byte[] binary(JsonNode value) {
        try {
            return value.binaryValue();
        } catch (IOException invalid) {
            throw new IllegalArgumentException("MySQL binary parameter is invalid");
        }
    }

    private static int utf8Length(String text) {
        if (!StandardCharsets.UTF_8.newEncoder().canEncode(text)) {
            throw new IllegalArgumentException("MySQL SQL and bind values must be valid UTF-8");
        }
        return text.getBytes(StandardCharsets.UTF_8).length;
    }
}
