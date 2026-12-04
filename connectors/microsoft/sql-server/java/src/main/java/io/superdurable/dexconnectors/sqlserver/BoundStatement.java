// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import com.fasterxml.jackson.databind.JsonNode;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.sql.CallableStatement;
import java.sql.SQLException;
import java.sql.Types;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.StringJoiner;

final class BoundStatement {
    private static final int MAX_PARAMETERS = 2098;
    private static final Set<String> READ_WORDS = new HashSet<>(Arrays.asList("SELECT", "WITH"));
    private static final Set<String> WRITE_WORDS = new HashSet<>(Arrays.asList("INSERT", "UPDATE", "DELETE", "MERGE", "WITH"));
    private static final Set<String> DENIED_WORDS = new HashSet<>(Arrays.asList(
            "BEGIN", "COMMIT", "ROLLBACK", "SAVE", "TRAN", "TRANSACTION", "DISTRIBUTED", "EXEC", "EXECUTE",
            "USE", "SETUSER", "REVERT", "IF", "WHILE", "GOTO", "RETURN", "BREAK", "CONTINUE", "WAITFOR",
            "DECLARE", "DEALLOCATE", "CREATE", "ALTER", "DROP", "TRUNCATE", "GRANT", "DENY", "REVOKE",
            "TRIGGER", "STATISTICS", "BACKUP", "RESTORE", "DBCC", "KILL", "SHUTDOWN", "RECONFIGURE", "CHECKPOINT",
            "LOAD", "DUMP", "BULK", "OPENROWSET", "OPENDATASOURCE", "OPENQUERY", "ROWCOUNT", "TEXTSIZE",
            "IDENTITY_INSERT", "PRINT", "RAISERROR", "READTEXT", "WRITETEXT", "UPDATETEXT"));

    final String sql;
    private final List<JsonNode> values;
    private final String declarations;

    BoundStatement(String sql, List<JsonNode> parameters) {
        this(sql, parameters, false);
    }

    BoundStatement(String sql, List<JsonNode> parameters, boolean isWrite) {
        if (sql == null || sql.indexOf(0) >= 0 || utf8Length(sql) > 1 << 20) {
            throw invalid("SQL Server statement must be valid UTF-8 without NUL and at most 1 MiB");
        }
        if (parameters.size() > MAX_PARAMETERS) throw invalid("SQL Server supports at most 2098 bind values");
        validateTokens(sql, parameters.size(), isWrite);
        this.sql = sql;
        this.values = parameters;
        StringJoiner types = new StringJoiner(", ");
        long bytes = 0;
        for (int index = 0; index < parameters.size(); index++) {
            JsonNode value = parameters.get(index);
            bytes += parameterBytes(value);
            if (bytes > 16 << 20) throw invalid("SQL Server parameters exceed 16 MiB");
            types.add("@p" + (index + 1) + " " + parameterType(value));
        }
        this.declarations = types.toString();
    }

    String procedure() {
        StringJoiner placeholders = new StringJoiner(",", "{call sp_executesql(", ")}");
        for (int index = 0; index < values.size() + 2; index++) placeholders.add("?");
        return placeholders.toString();
    }

    void bind(CallableStatement statement) throws SQLException {
        statement.setNString(1, sql);
        statement.setNString(2, declarations);
        for (int index = 0; index < values.size(); index++) {
            JsonNode value = values.get(index);
            int position = index + 3;
            if (value == null || value.isNull()) statement.setNull(position, Types.NVARCHAR);
            else if (value.isBinary()) statement.setBytes(position, binary(value));
            else if (value.isBoolean()) statement.setBoolean(position, value.booleanValue());
            else if (value.isIntegralNumber() && value.canConvertToLong()) statement.setLong(position, value.longValue());
            else if (value.isFloat() || value.isDouble()) statement.setDouble(position, value.doubleValue());
            else statement.setNString(position, value.isTextual() ? value.textValue() : value.toString());
        }
    }

    private static void validateTokens(String sql, int parameterCount, boolean isWrite) {
        List<String> tokens = tokens(sql);
        int first = 0;
        while (first < tokens.size() && "(".equals(tokens.get(first))) first++;
        Set<String> leadingWords = isWrite ? WRITE_WORDS : READ_WORDS;
        if (first == tokens.size() || !leadingWords.contains(tokens.get(first).toUpperCase(Locale.ROOT))) {
            throw invalid(isWrite ? "SQL Server write requires INSERT, UPDATE, DELETE, MERGE, or WITH"
                    : "SQL Server query requires SELECT or WITH");
        }
        boolean[] seen = new boolean[parameterCount];
        boolean ended = false;
        for (int index = first; index < tokens.size(); index++) {
            String token = tokens.get(index);
            if (";".equals(token)) {
                ended = true;
                continue;
            }
            if (ended) throw invalid("SQL Server accepts only one statement");
            String word = token.toUpperCase(Locale.ROOT);
            if (DENIED_WORDS.contains(word) && !isUseHint(tokens, index, word)) {
                throw invalid("SQL Server statement contains a disallowed keyword");
            }
            if (token.startsWith("@") && !token.startsWith("@@")) {
                int position = parameterPosition(token);
                if (position > parameterCount) throw invalid("SQL Server placeholder has no bound value");
                seen[position - 1] = true;
            }
        }
        for (boolean used : seen) if (!used) throw invalid("SQL Server bind value has no referenced placeholder");
    }

    private static List<String> tokens(String sql) {
        List<String> tokens = new ArrayList<>();
        int start = 0;
        while (start < sql.length()) {
            int character = sql.codePointAt(start);
            int next = start + Character.charCount(character);
            if (Character.isWhitespace(character) || Character.isSpaceChar(character)) {
                start = next;
            } else if (sql.startsWith("--", start)) {
                start = next + 1;
                while (start < sql.length() && sql.charAt(start) != '\n' && sql.charAt(start) != '\r') start++;
            } else if (sql.startsWith("/*", start)) {
                start = blockCommentEnd(sql, start + 2);
            } else if (character == '\'' || character == '"' || character == '[') {
                tokens.add("<quoted>");
                start = quotedEnd(sql, next, character == '[' ? ']' : character);
            } else if (isIdentifier(character)) {
                while (next < sql.length() && isIdentifier(sql.codePointAt(next))) {
                    next += Character.charCount(sql.codePointAt(next));
                }
                tokens.add(sql.substring(start, next));
                start = next;
            } else {
                tokens.add(sql.substring(start, next));
                start = next;
            }
        }
        return tokens;
    }

    private static boolean isIdentifier(int character) {
        return Character.isLetterOrDigit(character) || character == '@' || character == '_'
                || character == '#' || character == '$';
    }

    private static int blockCommentEnd(String sql, int offset) {
        int depth = 1;
        while (offset + 1 < sql.length()) {
            if (sql.startsWith("/*", offset)) {
                depth++;
                offset += 2;
            } else if (sql.startsWith("*/", offset)) {
                offset += 2;
                if (--depth == 0) return offset;
            } else {
                offset++;
            }
        }
        throw invalid("SQL Server statement contains an unterminated block comment");
    }

    private static int quotedEnd(String sql, int offset, int closing) {
        for (int index = offset; index < sql.length(); index++) {
            if (sql.charAt(index) != closing) continue;
            if (index + 1 == sql.length() || sql.charAt(index + 1) != closing) return index + 1;
            index++;
        }
        throw invalid("SQL Server statement contains an unterminated quoted value or identifier");
    }

    private static int parameterPosition(String token) {
        if (!token.matches("@p[1-9][0-9]{0,3}")) {
            throw invalid("SQL Server bind variables must be lowercase @p1 through @pN");
        }
        return Integer.parseInt(token.substring(2));
    }

    private static boolean isUseHint(List<String> tokens, int index, String word) {
        if (!"USE".equals(word) || index + 1 == tokens.size()) return false;
        String following = tokens.get(index + 1);
        return "HINT".equalsIgnoreCase(following) || "PLAN".equalsIgnoreCase(following);
    }

    private static String parameterType(JsonNode value) {
        if (value == null || value.isNull()) return "nvarchar(1)";
        if (value.isBinary()) return "varbinary(max)";
        if (value.isBoolean()) return "bit";
        if (value.isIntegralNumber() && value.canConvertToLong()) return "bigint";
        if (value.isFloat() || value.isDouble()) return "float";
        return "nvarchar(max)";
    }

    private static int parameterBytes(JsonNode value) {
        if (value == null || value.isNull()) return 0;
        if (value.isBinary()) return binary(value).length;
        if (value.isBoolean()) return 1;
        if (value.isFloat() || value.isDouble()) {
            if (!Double.isFinite(value.doubleValue())) throw invalid("SQL Server cannot bind NaN or Infinity");
            return Long.BYTES;
        }
        if (value.isIntegralNumber() && value.canConvertToLong()) return Long.BYTES;
        return utf8Length(value.isTextual() ? value.textValue() : value.toString());
    }

    private static byte[] binary(JsonNode value) {
        try {
            return value.binaryValue();
        } catch (IOException invalid) {
            throw invalid("SQL Server binary parameter is invalid");
        }
    }

    private static int utf8Length(String text) {
        if (!StandardCharsets.UTF_8.newEncoder().canEncode(text)) throw invalid("SQL Server requires valid UTF-8");
        return text.getBytes(StandardCharsets.UTF_8).length;
    }

    private static IllegalArgumentException invalid(String message) {
        return new IllegalArgumentException(message);
    }
}
