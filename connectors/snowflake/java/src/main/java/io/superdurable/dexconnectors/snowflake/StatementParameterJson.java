// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.core.*;
import com.fasterxml.jackson.databind.*;

import java.io.IOException;
import java.math.*;
import java.time.OffsetDateTime;
import java.util.Base64;

/** Preserve Java binding types without native JSON equivalents when Dex persists a Flow input. */
final class StatementParameterJson {
    private StatementParameterJson() {}

    static final class Encoder extends JsonSerializer<Object> {
        @Override
        public void serialize(Object value, JsonGenerator out, SerializerProvider provider)
                throws IOException {
            if (value instanceof byte[])
                tag(out, "binary", Base64.getEncoder().encodeToString((byte[]) value));
            else if (value instanceof OffsetDateTime) tag(out, "timestamp", value.toString());
            else if (value instanceof BigDecimal) tag(out, "decimal", value.toString());
            else if (value instanceof JsonNode) tag(out, "json", value.toString());
            else if (value instanceof Float || value instanceof Double) {
                double number = ((Number) value).doubleValue();
                if (!Double.isFinite(number))
                    throw JsonMappingException.from(
                            out, "Snowflake floating-point binding must be finite");
                out.writeNumber(value.toString());
            } else if (value instanceof String
                    || value instanceof Boolean
                    || value instanceof Byte
                    || value instanceof Short
                    || value instanceof Integer
                    || value instanceof Long
                    || value instanceof BigInteger) provider.defaultSerializeValue(value, out);
            else throw JsonMappingException.from(out, "Unsupported Snowflake parameter type");
        }

        private static void tag(JsonGenerator out, String type, String value) throws IOException {
            out.writeStartObject();
            out.writeStringField("type", type);
            out.writeStringField("value", value);
            out.writeEndObject();
        }
    }

    static final class Decoder extends JsonDeserializer<Object> {
        @Override
        public Object deserialize(JsonParser in, DeserializationContext context)
                throws IOException {
            switch (in.currentToken()) {
                case VALUE_NUMBER_INT:
                    return in.getBigIntegerValue();
                case VALUE_NUMBER_FLOAT:
                    return in.getDoubleValue();
                case VALUE_TRUE:
                    return true;
                case VALUE_FALSE:
                    return false;
                case VALUE_STRING:
                    return in.getText();
                case START_OBJECT:
                    JsonNode object = context.readTree(in);
                    if (object.size() != 2
                            || !object.path("type").isTextual()
                            || !object.path("value").isTextual()) break;
                    String text = object.get("value").textValue();
                    try {
                        switch (object.get("type").textValue()) {
                            case "binary":
                                return Base64.getDecoder().decode(text);
                            case "timestamp":
                                return OffsetDateTime.parse(text);
                            case "decimal":
                                return new BigDecimal(text);
                            case "json":
                                JsonNode node =
                                        SnowflakeClient.JSON
                                                .reader()
                                                .with(
                                                        DeserializationFeature
                                                                .USE_BIG_DECIMAL_FOR_FLOATS)
                                                .readTree(text);
                                if (node != null && !node.isMissingNode()) return node;
                                break;
                            default:
                                break;
                        }
                    } catch (RuntimeException | IOException invalid) {
                        throw JsonMappingException.from(in, "Malformed typed Snowflake parameter");
                    }
                    break;
                default:
                    break;
            }
            throw JsonMappingException.from(in, "Unsupported Snowflake parameter");
        }
    }
}
