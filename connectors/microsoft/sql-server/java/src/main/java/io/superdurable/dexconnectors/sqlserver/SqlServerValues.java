// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.sql.ResultSet;
import java.sql.ResultSetMetaData;
import java.sql.SQLException;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.OffsetDateTime;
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
import java.util.UUID;

final class SqlServerValues {
    static final ObjectMapper JSON = new ObjectMapper()
            .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
            .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS);
    private static final JsonNodeFactory NODES = JsonNodeFactory.instance;
    private static final Set<String> TEXT = new HashSet<>(Arrays.asList(
            "CHAR", "VARCHAR", "TEXT", "NCHAR", "NVARCHAR", "NTEXT", "XML"));

    private SqlServerValues() {}

    static RowSet read(ResultSet result, SqlServerConfig settings) throws SQLException {
        List<RowSet.Column> columns = columns(result.getMetaData());
        List<Map<String, JsonNode>> rows = new ArrayList<>();
        int remaining = settings.maxResponseBytes - 2;
        while (result.next()) {
            if (rows.size() == settings.maxRows) return new RowSet(columns, rows, true);
            try {
                Map<String, JsonNode> row = new LinkedHashMap<>();
                int valueBudget = remaining;
                for (int index = 0; index < columns.size(); index++) {
                    RowSet.Column column = columns.get(index);
                    JsonNode value = readValue(result, index + 1, column.typeName, valueBudget);
                    valueBudget -= JSON.writeValueAsBytes(value).length;
                    if (valueBudget < 0) throw new RowTooLarge();
                    row.put(column.name, value);
                }
                remaining -= JSON.writeValueAsBytes(row).length + 1;
                if (remaining < 0) throw new RowTooLarge();
                rows.add(row);
            } catch (RowTooLarge tooLarge) {
                return new RowSet(columns, rows, true);
            } catch (IOException | IllegalArgumentException | DateTimeParseException invalid) {
                throw SqlServerFailure.invalidResponse();
            }
        }
        return new RowSet(columns, rows, false);
    }

    private static List<RowSet.Column> columns(ResultSetMetaData metadata) throws SQLException {
        List<RowSet.Column> columns = new ArrayList<>();
        Set<String> names = new HashSet<>();
        for (int index = 1; index <= metadata.getColumnCount(); index++) {
            String name = metadata.getColumnLabel(index);
            if (name == null || name.isEmpty() || !names.add(name)) {
                throw new IllegalArgumentException("SQL Server result requires nonempty and unique column aliases");
            }
            String type = metadata.getColumnTypeName(index).toUpperCase(Locale.ROOT);
            columns.add(new RowSet.Column(name, "NUMERIC".equals(type) ? "DECIMAL" : type));
        }
        return columns;
    }

    private static JsonNode readValue(ResultSet row, int index, String type, int budget)
            throws SQLException, IOException, RowTooLarge {
        if (TEXT.contains(type)) return readText(row.getCharacterStream(index), budget);
        switch (type) {
            case "BINARY": case "VARBINARY": case "IMAGE": case "TIMESTAMP": case "ROWVERSION":
            case "GEOGRAPHY": case "GEOMETRY": case "HIERARCHYID":
                return readBinary(row.getBinaryStream(index), budget);
            case "SQL_VARIANT":
                if (row.getObject(index) == null) return NODES.nullNode();
                throw SqlServerFailure.invalidResponse();
            default:
                break;
        }
        String text = row.getString(index);
        if (text == null) return NODES.nullNode();
        switch (type) {
            case "TINYINT": case "SMALLINT": case "INT":
                return NODES.numberNode(Long.parseLong(text));
            case "BIGINT":
                return NODES.textNode(Long.toString(Long.parseLong(text)));
            case "BIT":
                return NODES.booleanNode(row.getBoolean(index));
            case "REAL": case "FLOAT":
                double number = Double.parseDouble(text);
                if (!Double.isFinite(number)) throw SqlServerFailure.invalidResponse();
                return NODES.numberNode(number);
            case "DECIMAL": case "MONEY": case "SMALLMONEY":
                return NODES.textNode(row.getBigDecimal(index).toPlainString());
            case "UNIQUEIDENTIFIER":
                return NODES.textNode(UUID.fromString(text).toString());
            case "DATE":
                return NODES.textNode(LocalDate.parse(text).toString());
            case "TIME":
                LocalTime.parse(text);
                return NODES.textNode(trimFraction(text));
            case "DATETIME": case "DATETIME2": case "SMALLDATETIME":
                String datetime = text.replace(' ', 'T');
                LocalDateTime.parse(datetime);
                return NODES.textNode(trimFraction(datetime));
            case "DATETIMEOFFSET":
                int offset = text.lastIndexOf(' ');
                if (offset < 0) throw SqlServerFailure.invalidResponse();
                String timestamp = text.substring(0, offset).replace(' ', 'T');
                String zone = text.substring(offset + 1);
                OffsetDateTime.parse(timestamp + zone);
                return NODES.textNode(trimFraction(timestamp) + ("+00:00".equals(zone) ? "Z" : zone));
            default:
                return readBinary(row.getBinaryStream(index), budget);
        }
    }

    private static String trimFraction(String text) {
        return text.indexOf('.') >= 0 ? text.replaceFirst("0+$", "").replaceFirst("\\.$", "") : text;
    }

    private static JsonNode readText(Reader stream, int budget) throws IOException, RowTooLarge {
        if (stream == null) return NODES.nullNode();
        StringBuilder text = new StringBuilder();
        char[] buffer = new char[4096];
        for (int count; (count = stream.read(buffer, 0, Math.min(buffer.length, budget - text.length() + 1))) != -1;) {
            if (text.length() + count > budget) throw new RowTooLarge();
            text.append(buffer, 0, count);
        }
        stream.close();
        if (!StandardCharsets.UTF_8.newEncoder().canEncode(text)) throw SqlServerFailure.invalidResponse();
        return NODES.textNode(text.toString());
    }

    private static JsonNode readBinary(InputStream stream, int budget) throws IOException, RowTooLarge {
        if (stream == null) return NODES.nullNode();
        int limit = budget / 4 * 3;
        byte[] buffer = new byte[8192];
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        for (int size; (size = stream.read(buffer, 0, Math.min(buffer.length, limit - bytes.size() + 1))) != -1;) {
            if (bytes.size() + size > limit) throw new RowTooLarge();
            bytes.write(buffer, 0, size);
        }
        stream.close();
        return NODES.textNode(Base64.getEncoder().encodeToString(bytes.toByteArray()));
    }

    private static final class RowTooLarge extends Exception {
        private static final long serialVersionUID = 1L;
    }
}
