// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeFormatterBuilder;
import java.time.temporal.ChronoField;
import java.util.ArrayList;
import java.util.Base64;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.postgresql.core.Field;
import org.postgresql.core.Tuple;

final class PostgreSqlValues {
    static final ObjectMapper JSON = new ObjectMapper()
            .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS, DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNodeFactory NODES = JsonNodeFactory.instance;
    private static final DateTimeFormatter TIMESTAMP = new DateTimeFormatterBuilder()
            .appendPattern("uuuu-MM-dd'T'HH:mm:ss")
            .appendFraction(ChronoField.NANO_OF_SECOND, 0, 9, true).toFormatter();

    static List<RowSet.Column> describe(Field[] fields) {
        List<RowSet.Column> columns = new ArrayList<>(fields.length);
        Set<String> names = new HashSet<>();
        for (Field field : fields) {
            String name = field.getColumnLabel();
            if (!names.add(name)) throw new IllegalArgumentException("PostgreSQL result columns require unique aliases");
            columns.add(new RowSet.Column(name, typeName(field.getOID()), Integer.toUnsignedLong(field.getOID())));
        }
        return columns;
    }

    static Map<String, JsonNode> read(List<RowSet.Column> columns, Tuple tuple) {
        if (tuple.fieldCount() != columns.size()) throw PostgreSqlFailure.invalidResponse();
        Map<String, JsonNode> row = new LinkedHashMap<>();
        try {
            for (int index = 0; index < columns.size(); index++) {
                RowSet.Column column = columns.get(index);
                byte[] bytes = tuple.get(index);
                if (bytes == null) {
                    row.put(column.name, NODES.nullNode());
                } else {
                    String text = StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(bytes)).toString();
                    row.put(column.name, decode((int) column.typeOid, text));
                }
            }
        } catch (IOException | IllegalArgumentException | java.time.DateTimeException malformed) {
            throw PostgreSqlFailure.invalidResponse();
        }
        return row;
    }

    static long jsonSize(Map<String, JsonNode> row) {
        try {
            String json = JSON.writeValueAsString(row);
            long bytes = json.getBytes(StandardCharsets.UTF_8).length;
            for (int index = 0; index < json.length(); index++) {
                char value = json.charAt(index);
                if (value == '<' || value == '>' || value == '&') bytes += 5;
                if (value == '\u2028' || value == '\u2029') bytes += 3;
            }
            return bytes;
        } catch (IOException malformed) {
            throw PostgreSqlFailure.invalidResponse();
        }
    }

    private static JsonNode decode(int typeOid, String value) throws IOException {
        switch (typeOid) {
            case 16:
                if (value.equals("t")) return NODES.booleanNode(true);
                if (value.equals("f")) return NODES.booleanNode(false);
                throw PostgreSqlFailure.invalidResponse();
            case 17: return NODES.textNode(Base64.getEncoder().encodeToString(hexBytea(value)));
            case 20:
                if (!value.matches("-?[0-9]+")) throw PostgreSqlFailure.invalidResponse();
                return NODES.textNode(value);
            case 21: case 23: return NODES.numberNode(Integer.parseInt(value));
            case 700: case 701:
                if (specialNumber(value)) return NODES.textNode(value);
                double number = Double.parseDouble(value);
                if (!Double.isFinite(number)) throw PostgreSqlFailure.invalidResponse();
                return NODES.numberNode(number);
            case 1700:
                if (!specialNumber(value)) new java.math.BigDecimal(value);
                return NODES.textNode(value);
            case 114: case 3802:
                JsonNode json = JSON.readTree(value);
                if (json == null || json.isMissingNode()) throw PostgreSqlFailure.invalidResponse();
                return json;
            case 1114: case 1184: return NODES.textNode(timestamp(value, typeOid == 1184));
            default: return NODES.textNode(value);
        }
    }

    private static boolean specialNumber(String value) {
        return value.equals("NaN") || value.equals("Infinity") || value.equals("-Infinity");
    }

    private static byte[] hexBytea(String value) {
        if (!value.startsWith("\\x") || value.length() % 2 != 0) throw PostgreSqlFailure.invalidResponse();
        byte[] bytes = new byte[(value.length() - 2) / 2];
        for (int index = 0; index < bytes.length; index++) {
            int high = Character.digit(value.charAt(2 + index * 2), 16);
            int low = Character.digit(value.charAt(3 + index * 2), 16);
            if (high < 0 || low < 0) throw PostgreSqlFailure.invalidResponse();
            bytes[index] = (byte) (high * 16 + low);
        }
        return bytes;
    }

    private static String timestamp(String value, boolean utc) {
        if (value.equals("infinity") || value.equals("-infinity") || value.endsWith(" BC")
                || value.indexOf('-') > 4) return value;
        if (utc && !value.endsWith("+00")) throw PostgreSqlFailure.invalidResponse();
        String local = (utc ? value.substring(0, value.length() - 3) : value).replace(' ', 'T');
        return TIMESTAMP.format(LocalDateTime.parse(local)) + (utc ? "Z" : "");
    }

    private static String typeName(int oid) {
        switch (oid) {
            case 16: return "bool";
            case 17: return "bytea";
            case 18: return "char";
            case 19: return "name";
            case 20: return "int8";
            case 21: return "int2";
            case 23: return "int4";
            case 25: return "text";
            case 26: return "oid";
            case 114: return "json";
            case 142: return "xml";
            case 650: return "cidr";
            case 700: return "float4";
            case 701: return "float8";
            case 790: return "money";
            case 829: return "macaddr";
            case 869: return "inet";
            case 1042: return "bpchar";
            case 1043: return "varchar";
            case 1082: return "date";
            case 1083: return "time";
            case 1114: return "timestamp";
            case 1184: return "timestamptz";
            case 1186: return "interval";
            case 1266: return "timetz";
            case 1560: return "bit";
            case 1562: return "varbit";
            case 1700: return "numeric";
            case 2950: return "uuid";
            case 3802: return "jsonb";
            case 4072: return "jsonpath";
            default: return "";
        }
    }
}
