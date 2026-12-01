// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mysql;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import java.io.IOException;
import java.math.BigInteger;
import java.nio.ByteBuffer;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.StandardCharsets;
import java.sql.ResultSet;
import java.sql.ResultSetMetaData;
import java.sql.SQLException;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Base64;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

final class MySqlValues {
    static final ObjectMapper JSON = new ObjectMapper()
            .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
            .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS);
    private static final JsonNodeFactory NODES = JsonNodeFactory.instance;
    private static final Set<String> BINARY_TYPES = new HashSet<>(Arrays.asList(
            "BINARY", "VARBINARY", "TINYBLOB", "BLOB", "MEDIUMBLOB", "LONGBLOB", "GEOMETRY", "VECTOR"));

    private MySqlValues() {}

    static RowSet read(ResultSet rows, MySqlConfig settings) throws SQLException {
        List<RowSet.Column> columns = columns(rows.getMetaData());
        List<Map<String, JsonNode>> values = new ArrayList<>();
        long encodedBytes = 2;
        while (true) {
            try {
                if (!rows.next()) return new RowSet(columns, values, false);
            } catch (SQLException unavailable) {
                if (MySqlFailure.isOversizedReply(unavailable)) return new RowSet(columns, values, true);
                throw unavailable;
            }
            if (values.size() == settings.maxRows) return new RowSet(columns, values, true);
            Map<String, JsonNode> row = new LinkedHashMap<>();
            for (int index = 0; index < columns.size(); index++) {
                RowSet.Column column = columns.get(index);
                row.put(column.name, decode(rows, index + 1, column.typeName));
            }
            encodedBytes += jsonSize(row) + 1;
            if (encodedBytes > settings.maxResponseBytes) return new RowSet(columns, values, true);
            values.add(row);
        }
    }

    static List<RowSet.Column> columns(ResultSetMetaData metadata) throws SQLException {
        List<RowSet.Column> columns = new ArrayList<>();
        Set<String> names = new HashSet<>();
        for (int index = 1; index <= metadata.getColumnCount(); index++) {
            String name = metadata.getColumnLabel(index);
            if (!names.add(name)) throw new IllegalArgumentException("MySQL result requires unique column aliases");
            columns.add(new RowSet.Column(name, typeName(metadata.getColumnTypeName(index))));
        }
        return columns;
    }

    static String typeName(String jdbcType) {
        String type = jdbcType.toUpperCase(Locale.ROOT);
        boolean unsigned = type.endsWith(" UNSIGNED");
        if (unsigned) type = type.substring(0, type.length() - " UNSIGNED".length());
        if (type.equals("INTEGER")) type = "INT";
        return unsigned ? "UNSIGNED " + type : type;
    }

    private static JsonNode decode(ResultSet rows, int index, String type) throws SQLException {
        try {
            if (BINARY_TYPES.contains(type) || "BIT".equals(type)) {
                byte[] bytes = rows.getBytes(index);
                if (bytes == null) return NODES.nullNode();
                return NODES.textNode("BIT".equals(type) ? new BigInteger(1, bytes).toString()
                        : Base64.getEncoder().encodeToString(bytes));
            }
            String value = rows.getString(index);
            if (value == null) return NODES.nullNode();
            switch (type) {
                case "TINYINT": case "UNSIGNED TINYINT": case "SMALLINT": case "UNSIGNED SMALLINT":
                case "MEDIUMINT": case "UNSIGNED MEDIUMINT": case "INT": case "UNSIGNED INT": case "YEAR":
                    return NODES.numberNode(Long.parseLong(value));
                case "BIGINT": return NODES.textNode(Long.toString(Long.parseLong(value)));
                case "UNSIGNED BIGINT": return NODES.textNode(Long.toUnsignedString(Long.parseUnsignedLong(value)));
                case "DECIMAL":
                    if (!value.matches("-?[0-9]+(?:\\.[0-9]+)?")) throw MySqlFailure.invalidResponse();
                    return NODES.textNode(value);
                case "FLOAT": case "DOUBLE":
                    double number = Double.parseDouble(value);
                    if (!Double.isFinite(number)) throw MySqlFailure.invalidResponse();
                    return NODES.numberNode(number);
                case "JSON":
                    JsonNode json = JSON.readTree(value);
                    if (json == null || json.isMissingNode()) throw MySqlFailure.invalidResponse();
                    return json;
                case "DATE":
                    if (!value.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) throw MySqlFailure.invalidResponse();
                    return NODES.textNode(value);
                case "TIME":
                    if (!value.matches("-?[0-9]{2,3}:[0-9]{2}:[0-9]{2}(?:\\.[0-9]{1,6})?")) throw MySqlFailure.invalidResponse();
                    return NODES.textNode(value);
                case "DATETIME": case "TIMESTAMP":
                    return NODES.textNode(dateTime(value, "TIMESTAMP".equals(type)));
                case "NULL": return NODES.nullNode();
                default:
                    byte[] bytes = rows.getBytes(index);
                    return NODES.textNode(utf8(bytes));
            }
        } catch (IOException | NumberFormatException | java.sql.SQLDataException invalid) {
            throw MySqlFailure.invalidResponse();
        }
    }

    private static String dateTime(String text, boolean utc) {
        if (!text.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}(?: [0-9]{2}:[0-9]{2}:[0-9]{2}(?:\\.[0-9]{1,6})?)?")) {
            throw MySqlFailure.invalidResponse();
        }
        try {
            String iso = text.replace(' ', 'T') + (text.length() == 10 ? "T00:00:00" : "");
            String formatted = LocalDateTime.parse(iso).format(DateTimeFormatter.ISO_LOCAL_DATE_TIME);
            if (formatted.indexOf('.') >= 0) formatted = formatted.replaceFirst("0+$", "");
            return formatted + (utc ? "Z" : "");
        } catch (DateTimeParseException incomplete) {
            return text;
        }
    }

    private static String utf8(byte[] bytes) throws CharacterCodingException {
        return StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(bytes)).toString();
    }

    private static int jsonSize(Map<String, JsonNode> row) {
        try {
            return JSON.writeValueAsBytes(row).length;
        } catch (IOException invalid) {
            throw MySqlFailure.invalidResponse();
        }
    }
}
