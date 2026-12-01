// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import com.fasterxml.jackson.databind.JsonNode;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import org.postgresql.core.NativeQuery;
import org.postgresql.core.ParameterList;
import org.postgresql.core.Parser;
import org.postgresql.core.SqlCommand;
import org.postgresql.core.v3.SqlSerializationContext;

final class BoundStatement {
    private static final Set<String> CONNECTOR_COMMANDS = new HashSet<>(Arrays.asList(
            "ABORT", "BEGIN", "COMMIT", "COPY", "END", "PREPARE", "RELEASE", "ROLLBACK", "SAVEPOINT", "START"));
    private static final int MAX_PARAMETERS = 65535;
    final String sql;
    final List<String> values;

    BoundStatement(String sql, List<JsonNode> parameters) {
        if (sql == null || sql.trim().isEmpty() || utf8Length(sql) > 1 << 20) {
            throw new IllegalArgumentException("PostgreSQL statement must be nonblank and at most 1 MiB");
        }
        if (parameters.size() > MAX_PARAMETERS) {
            throw new IllegalArgumentException("PostgreSQL supports at most 65535 bind values");
        }
        this.sql = sql;
        this.values = new ArrayList<>(parameters.size());
        long bytes = 0;
        for (JsonNode value : parameters) {
            String text = value == null || value.isNull() ? null
                    : value.isTextual() ? value.textValue() : value.toString();
            if (text != null) bytes += utf8Length(text);
            if (bytes > 16 << 20) throw new IllegalArgumentException("PostgreSQL bind values exceed 16 MiB");
            values.add(text);
        }
    }

    NativeQuery nativeQuery(boolean standardStrings) {
        char[] source = sql.toCharArray();
        int count = 0;
        boolean firstToken = true;
        for (int offset = 0; offset < source.length; offset++) {
            char character = source[offset];
            char next = offset + 1 < source.length ? source[offset + 1] : 0;
            if (character == '-' && next == '-') {
                offset = Parser.parseLineComment(source, offset);
                continue;
            }
            if (character == '/' && next == '*') {
                offset = Parser.parseBlockComment(source, offset);
                continue;
            }
            if (Parser.isSpace(character) || character == ';') continue;
            if (Parser.isIdentifierStartChar(character)) {
                int start = offset;
                while (offset + 1 < source.length && Parser.isIdentifierContChar(source[offset + 1])) offset++;
                if (firstToken && CONNECTOR_COMMANDS.contains(sql.substring(start, offset + 1).toUpperCase(Locale.ROOT))) {
                    throw new IllegalArgumentException("Transaction control, COPY, and PREPARE are owned by the connector");
                }
            } else if (character == '\'') {
                offset = Parser.parseSingleQuotes(source, offset, standardStrings);
            } else if (character == '"') {
                offset = Parser.parseDoubleQuotes(source, offset);
            } else if (character == '$') {
                if (next >= '0' && next <= '9') {
                    int index = 0;
                    while (offset + 1 < source.length) {
                        char digit = source[offset + 1];
                        if (digit < '0' || digit > '9') break;
                        offset++;
                        index = index * 10 + digit - '0';
                        if (index > MAX_PARAMETERS) {
                            throw new IllegalArgumentException("PostgreSQL placeholder exceeds 65535");
                        }
                    }
                    count = Math.max(count, index);
                } else {
                    offset = Parser.parseDollarQuotes(source, offset);
                }
            }
            firstToken = false;
        }
        if (count != values.size()) {
            throw new IllegalArgumentException("PostgreSQL statement uses " + count
                    + " placeholders but " + values.size() + " values were bound");
        }
        // Parameter count is used for binding. The native SQL already contains its placeholders.
        return new NativeQuery(sql, new int[count], false, SqlCommand.BLANK, standardStrings) {
            @Override public String toString(ParameterList parameters, SqlSerializationContext context) {
                return "[PostgreSQL statement]";
            }
        };
    }

    private static int utf8Length(String text) {
        if (text.indexOf(0) >= 0 || !StandardCharsets.UTF_8.newEncoder().canEncode(text)) {
            throw new IllegalArgumentException("PostgreSQL SQL and bind values must be UTF-8 without NUL");
        }
        return text.getBytes(StandardCharsets.UTF_8).length;
    }
}
