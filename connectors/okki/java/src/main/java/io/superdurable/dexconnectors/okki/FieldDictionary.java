// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.okki;

import com.fasterxml.jackson.core.*;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class FieldDictionary {
    final long code;
    private final List<CustomerField> rows;

    private FieldDictionary(long code, List<CustomerField> rows) {
        this.code = code;
        this.rows = rows;
    }

    static FieldDictionary parse(byte[] body) throws IOException {
        String text = StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(body)).toString();
        try (JsonParser parser = OkkiClient.JSON.getFactory().createParser(text)) {
            if (parser.nextToken() != JsonToken.START_OBJECT) throw invalid();
            Long code = null;
            List<CustomerField> rows = null;
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String key = parser.currentName();
                JsonToken value = parser.nextToken();
                if ("code".equalsIgnoreCase(key)) {
                    if (value == JsonToken.VALUE_NULL) code = null;
                    else if (value == JsonToken.VALUE_NUMBER_INT) code = parser.getLongValue();
                    else throw invalid();
                } else if ("data".equalsIgnoreCase(key)) {
                    if (value == JsonToken.VALUE_NULL) rows = null;
                    else if (value == JsonToken.START_ARRAY) {
                        rows = new ArrayList<>();
                        while (parser.nextToken() != JsonToken.END_ARRAY) rows.add(row(parser));
                    } else throw invalid();
                } else parser.skipChildren();
            }
            if (code == null
                    || parser.currentToken() != JsonToken.END_OBJECT
                    || parser.nextToken() != null) throw invalid();
            return new FieldDictionary(code, rows);
        }
    }

    private static CustomerField row(JsonParser parser) throws IOException {
        if (parser.currentToken() == JsonToken.VALUE_NULL) return new CustomerField(null, "", 0);
        if (parser.currentToken() != JsonToken.START_OBJECT) throw invalid();
        String id = null, name = "";
        long type = 0;
        while (parser.nextToken() == JsonToken.FIELD_NAME) {
            String key = parser.currentName();
            JsonToken value = parser.nextToken();
            if ("id".equalsIgnoreCase(key)) {
                id =
                        value == JsonToken.VALUE_NULL
                                ? ""
                                : value == JsonToken.VALUE_STRING || value.isNumeric()
                                        ? parser.getText()
                                        : null;
                parser.skipChildren();
            } else if ("name".equalsIgnoreCase(key)) {
                if (value == JsonToken.VALUE_STRING) name = parser.getText();
                else if (value != JsonToken.VALUE_NULL) throw invalid();
            } else if ("field_type".equalsIgnoreCase(key)) {
                if (value == JsonToken.VALUE_NUMBER_INT) type = parser.getLongValue();
                else if (value != JsonToken.VALUE_NULL) throw invalid();
            } else parser.skipChildren();
        }
        return new CustomerField(id, name, type);
    }

    CustomerFields result() throws IOException {
        if (rows == null || rows.size() > 500) throw invalid();
        List<CustomerField> fields = new ArrayList<>();
        for (CustomerField field : rows) {
            if (field.id == null) throw invalid();
            if (field.id.isEmpty()) continue;
            if (field.id.getBytes(StandardCharsets.UTF_8).length > 128
                    || field.name.isEmpty()
                    || field.name.getBytes(StandardCharsets.UTF_8).length > 512
                    || field.fieldType <= 0) throw invalid();
            fields.add(field);
        }
        return new CustomerFields(fields);
    }

    private static IOException invalid() {
        return new IOException("Invalid OKKI field dictionary");
    }
}
