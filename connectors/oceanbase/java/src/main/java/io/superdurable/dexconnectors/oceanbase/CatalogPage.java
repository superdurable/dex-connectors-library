// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oceanbase;

import com.fasterxml.jackson.core.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class CatalogPage {
    // Go overlays repeated object and array members in provider order.
    private static final class Members extends ArrayList<Map.Entry<String, Object>> {}

    private static final Object NON_STRING = new Object();
    private final Members fields;

    private CatalogPage(Members fields) {
        this.fields = fields;
    }

    static CatalogPage parse(byte[] bytes) throws IOException {
        try (JsonParser parser =
                OceanBaseClient.JSON
                        .getFactory()
                        .createParser(new String(bytes, StandardCharsets.UTF_8))) {
            if (parser.nextToken() == null) throw new IOException("empty document");
            Object root = read(parser);
            if (parser.nextToken() != null) throw new IOException("trailing data");
            return new CatalogPage(object(root));
        }
    }

    private static Object read(JsonParser parser) throws IOException {
        switch (parser.currentToken()) {
            case START_OBJECT:
                Members fields = new Members();
                while (parser.nextToken() != JsonToken.END_OBJECT) {
                    if (parser.currentToken() != JsonToken.FIELD_NAME)
                        throw new IOException("invalid object");
                    String key = parser.currentName();
                    parser.nextToken();
                    fields.add(new AbstractMap.SimpleImmutableEntry<>(key, read(parser)));
                }
                return fields;
            case START_ARRAY:
                List<Object> array = new ArrayList<>();
                while (parser.nextToken() != JsonToken.END_ARRAY) array.add(read(parser));
                return array;
            case VALUE_STRING:
                return parser.getText();
            case VALUE_NULL:
                return null;
            case VALUE_NUMBER_INT:
                return parser.getBigIntegerValue();

            case VALUE_NUMBER_FLOAT:
                return NON_STRING;
            case VALUE_FALSE:
            case VALUE_TRUE:
                return parser.getBooleanValue();
            default:
                throw new IOException("invalid value");
        }
    }

    private static Members object(Object value) {
        if (value == null) return new Members();
        if (!(value instanceof Members)) throw new IllegalArgumentException("expected object");
        return (Members) value;
    }

    private static boolean sameField(String key, String name) {
        if (key.length() != name.length()) return false;
        for (int i = 0; i < name.length(); i++) {
            char c = key.charAt(i);
            if (c == 'ſ') c = 's';
            if (c == 'K') c = 'k';
            if (c > 127 || Character.toLowerCase(c) != Character.toLowerCase(name.charAt(i)))
                return false;
        }
        return true;
    }

    private static long number(Object value) {
        if (!(value instanceof java.math.BigInteger))
            throw new IllegalArgumentException("expected integer");
        return ((java.math.BigInteger) value).longValueExact();
    }

    private long total(String key) {
        Long number = null;
        for (Map.Entry<String, Object> f : fields)
            if (sameField(f.getKey(), key))
                number = f.getValue() == null ? null : number(f.getValue());
        if (number == null || number < 0) throw new IllegalArgumentException("invalid total");
        return number;
    }

    private static final class Rows {
        final List<Map<String, Object>> backing = new ArrayList<>();
        int length = -1;

        void overlay(Members fields, String key) {
            for (Map.Entry<String, Object> f : fields) {
                if (!sameField(f.getKey(), key)) continue;
                if (f.getValue() == null) {
                    backing.clear();
                    length = -1;
                    continue;
                }
                if (!(f.getValue() instanceof List) || f.getValue() instanceof Members)
                    throw new IllegalArgumentException("expected page items");
                List<?> values = (List<?>) f.getValue();
                length = values.size();
                if (length == 0) backing.clear();
                for (int index = 0; index < length; index++) {
                    if (index == backing.size()) backing.add(new HashMap<>());
                    for (Map.Entry<String, Object> field : object(values.get(index))) {
                        if (field.getValue() == null) continue;
                        if (sameField(field.getKey(), "instanceId"))
                            backing.get(index).put("id", text(field.getValue()));
                        if (sameField(field.getKey(), "instanceName"))
                            backing.get(index).put("name", text(field.getValue()));
                        if (sameField(field.getKey(), "state"))
                            backing.get(index).put("state", text(field.getValue()));
                        if (sameField(field.getKey(), "region"))
                            backing.get(index).put("region", text(field.getValue()));
                    }
                }
            }
        }

        private static String text(Object v) {
            if (!(v instanceof String)) throw new IllegalArgumentException("expected string");
            return (String) v;
        }
    }

    boolean success() {
        Boolean success = null;
        for (Map.Entry<String, Object> f : fields)
            if (sameField(f.getKey(), "success")) {
                if (f.getValue() != null && !(f.getValue() instanceof Boolean))
                    throw new IllegalArgumentException("invalid success");
                success = (Boolean) f.getValue();
            }
        if (success == null) throw new IllegalArgumentException("missing success");
        return success;
    }

    private boolean safe(String text, int max, OceanBaseClient.Credentials keys) {
        return !text.isEmpty()
                && text.getBytes(StandardCharsets.UTF_8).length <= max
                && !text.contains(keys.accessKeyId.reveal())
                && !text.contains(keys.accessKeySecret.reveal())
                && !text.contains(keys.projectId.reveal());
    }

    ListInstancesOutput decode(long page, long pageSize, OceanBaseClient.Credentials keys) {
        Rows rows = new Rows();
        for (Map.Entry<String, Object> f : fields)
            if (sameField(f.getKey(), "data")) rows.overlay(object(f.getValue()), "dataList");
        if (rows.length < 0 || rows.length > pageSize)
            throw new IllegalArgumentException("invalid page length");
        List<InstanceInfo> items = new ArrayList<>();
        for (Map<String, Object> row : rows.backing.subList(0, rows.length)) {
            String id = (String) row.getOrDefault("id", "");
            String name = (String) row.getOrDefault("name", "");
            String state = (String) row.getOrDefault("state", "");
            String region = (String) row.getOrDefault("region", "");
            if (!safe(id, 256, keys)
                    || !safe(name, 256, keys)
                    || !safe(state, 64, keys)
                    || !safe(region, 128, keys)) throw new IllegalArgumentException("invalid item");
            items.add(new InstanceInfo(id, name, state, region));
        }
        return new ListInstancesOutput(items, total("totalCount"), page, pageSize);
    }
}
