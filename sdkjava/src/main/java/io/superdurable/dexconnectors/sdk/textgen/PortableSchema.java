// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sdk.textgen;

import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.core.JsonToken;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.DecimalNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.io.IOException;
import java.math.BigDecimal;
import java.time.DateTimeException;
import java.time.LocalDate;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Iterator;
import java.util.Map;
import java.util.Set;
import java.util.regex.Pattern;

/** Validation shared by all model dialects before requesting structured output. */
final class PortableSchema {
    private static final Set<String> TYPES =
            set("object", "array", "string", "number", "integer", "boolean", "null");
    private static final Set<String> FORMATS = set("uuid", "date", "time", "date-time");

    private PortableSchema() {}

    private static Set<String> set(String... values) {
        return new HashSet<>(Arrays.asList(values));
    }

    static void validate(JsonNode root) {
        if (root == null
                || !root.path("type").isTextual()
                || !"object".equals(root.path("type").textValue()))
            throw invalid("", "root must have object type");
        validateNode(root, "", 1);
    }

    private static void validateNode(JsonNode node, String pointer, int depth) {
        if (depth > 10 || !node.isObject())
            throw invalid(pointer, "expected a schema object within 10 levels");
        String type = primaryType(node.get("type"), pointer);
        for (Iterator<Map.Entry<String, JsonNode>> fields = node.fields(); fields.hasNext(); ) {
            Map.Entry<String, JsonNode> field = fields.next();
            String name = field.getKey();
            JsonNode value = field.getValue();
            switch (name) {
                case "type":
                    break;
                case "title":
                case "description":
                    if (!value.isTextual()) throw invalid(pointer, "expected text annotation");
                    break;
                case "const":
                    validateScalar(value, pointer);
                    break;
                case "enum":
                    if (!value.isArray() || value.size() == 0)
                        throw invalid(pointer, "expected a nonempty enum");
                    for (JsonNode candidate : value) validateScalar(candidate, pointer);
                    break;
                case "properties":
                case "required":
                case "additionalProperties":
                    requireType(type, "object", pointer);
                    break;
                case "items":
                case "minItems":
                case "maxItems":
                    requireType(type, "array", pointer);
                    break;
                case "format":
                    if (!FORMATS.contains(value.textValue()))
                        throw invalid(pointer, "unsupported string format");
                    requireType(type, "string", pointer);
                    break;
                case "minLength":
                case "maxLength":
                    requireType(type, "string", pointer);
                    break;
                case "minimum":
                case "maximum":
                    if (!"number".equals(type) && !"integer".equals(type))
                        throw invalid(pointer, "numeric bounds require a number or integer");
                    number(value, pointer);
                    break;
                default:
                    throw invalid(pointer, "unsupported schema keyword");
            }
        }
        switch (type) {
            case "object":
                validateObject(node, pointer, depth);
                break;
            case "array":
                countBounds(node, pointer, "minItems", "maxItems");
                validateNode(node.path("items"), pointer + "/items", depth + 1);
                break;
            case "string":
                countBounds(node, pointer, "minLength", "maxLength");
                break;
            case "number":
            case "integer":
                if (node.has("minimum")
                        && node.has("maximum")
                        && number(node.get("minimum"), pointer)
                                        .compareTo(number(node.get("maximum"), pointer))
                                > 0) throw invalid(pointer, "minimum exceeds maximum");
                break;
            default:
                break;
        }
    }

    private static void validateObject(JsonNode node, String pointer, int depth) {
        JsonNode properties = node.path("properties"),
                required = node.path("required"),
                additional = node.path("additionalProperties");
        if (!properties.isObject()
                || !required.isArray()
                || !additional.isBoolean()
                || additional.booleanValue())
            throw invalid(
                    pointer,
                    "objects require properties, required, and additionalProperties false");
        Set<String> names = new HashSet<>();
        for (JsonNode key : required) {
            if (!key.isTextual() || !properties.has(key.textValue()) || !names.add(key.textValue()))
                throw invalid(pointer, "required must list declared names once");
        }
        if (names.size() != properties.size())
            throw invalid(pointer, "every property must be required");
        for (Iterator<Map.Entry<String, JsonNode>> fields = properties.fields();
                fields.hasNext(); ) {
            Map.Entry<String, JsonNode> property = fields.next();
            validateNode(
                    property.getValue(),
                    pointer
                            + "/properties/"
                            + property.getKey().replace("~", "~0").replace("/", "~1"),
                    depth + 1);
        }
    }

    private static String primaryType(JsonNode value, String pointer) {
        if (value != null && value.isTextual() && TYPES.contains(value.textValue()))
            return value.textValue();
        if (value != null && value.isArray() && value.size() == 2) {
            String left = value.get(0).textValue(), right = value.get(1).textValue();
            String type = "null".equals(left) ? right : "null".equals(right) ? left : null;
            if (TYPES.contains(type) && !"null".equals(type)) return type;
        }
        throw invalid(pointer, "expected a JSON type or a nullable pair");
    }

    private static void requireType(String actual, String expected, String pointer) {
        if (!expected.equals(actual))
            throw invalid(pointer, "keyword requires " + expected + " type");
    }

    private static void countBounds(JsonNode node, String pointer, String min, String max) {
        long low = count(node.get(min), pointer, 0),
                high = count(node.get(max), pointer, Long.MAX_VALUE);
        if (low > high) throw invalid(pointer, "minimum count exceeds maximum");
    }

    private static long count(JsonNode value, String pointer, long fallback) {
        if (value == null) return fallback;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw invalid(pointer, "count must be a nonnegative integer");
        return value.longValue();
    }

    private static void validateScalar(JsonNode value, String pointer) {
        if (value.isNumber()) {
            number(value, pointer);
            return;
        }
        if (!value.isNull() && !value.isTextual() && !value.isBoolean())
            throw invalid(pointer, "expected a JSON scalar");
    }

    private static BigDecimal number(JsonNode value, String pointer) {
        if (!value.isNumber()) throw invalid(pointer, "expected a number");
        return boundedDecimal(value.asText(), pointer);
    }

    private static BigDecimal boundedDecimal(String literal, String pointer) {
        if (literal.length() > 256) throw invalid(pointer, "number is out of range");
        int exponent = Math.max(literal.indexOf('e'), literal.indexOf('E'));
        try {
            if (exponent >= 0) {
                int power = Integer.parseInt(literal.substring(exponent + 1));
                if (power < -400 || power > 400) throw invalid(pointer, "number is out of range");
            }
            return new BigDecimal(literal);
        } catch (NumberFormatException invalidNumber) {
            throw invalid(pointer, "number is out of range");
        }
    }

    private static IllegalArgumentException invalid(String pointer, String message) {
        return new IllegalArgumentException(
                "structured output schema at "
                        + (pointer.isEmpty() ? "the root" : pointer)
                        + ": "
                        + message);
    }

    static String extract(StructuredOutput output, String text) {
        output.validate();
        String answer = stripFence(text);
        try (JsonParser reader = JSON.getFactory().createParser(answer)) {
            if (reader.nextToken() == null) throw invalid("", "expected one JSON value");
            JsonNode value = readValue(reader);
            if (reader.nextToken() != null) throw invalid("", "answer contains trailing data");
            validateInstance(value, output.schema, "");
        } catch (IOException badJson) {
            throw invalid("", "expected one JSON value");
        }
        return answer;
    }

    static final ObjectMapper JSON = new ObjectMapper();

    static JsonNode readValue(JsonParser reader) throws IOException {
        switch (reader.currentToken()) {
            case START_OBJECT:
                ObjectNode object = JSON.createObjectNode();
                while (reader.nextToken() == JsonToken.FIELD_NAME) {
                    String key = reader.currentName();
                    reader.nextToken();
                    object.set(key, readValue(reader));
                }
                return object;
            case START_ARRAY:
                ArrayNode array = JSON.createArrayNode();
                while (reader.nextToken() != JsonToken.END_ARRAY) array.add(readValue(reader));
                return array;
            case VALUE_NUMBER_INT:
            case VALUE_NUMBER_FLOAT:
                String raw = reader.getText();
                BigDecimal exact = boundedDecimal(raw, "");
                return reader.currentToken() == JsonToken.VALUE_NUMBER_INT
                        ? JSON.getNodeFactory().numberNode(exact.toBigIntegerExact())
                        : DecimalNode.valueOf(exact);
            case VALUE_STRING:
                return JSON.getNodeFactory().textNode(reader.getText());
            case VALUE_TRUE:
                return JSON.getNodeFactory().booleanNode(true);
            case VALUE_FALSE:
                return JSON.getNodeFactory().booleanNode(false);
            case VALUE_NULL:
                return JSON.getNodeFactory().nullNode();
            default:
                throw invalid("", "invalid JSON value");
        }
    }

    private static String stripFence(String text) {
        String trimmed = ModelIdRule.trimWhitespace(text);
        if (trimmed.length() < 6 || !trimmed.startsWith("```") || !trimmed.endsWith("```"))
            return trimmed;
        String inner = trimmed.substring(3, trimmed.length() - 3);
        int newline = inner.indexOf('\n');
        if (newline < 0) return trimmed;
        String info = ModelIdRule.trimWhitespace(inner.substring(0, newline));
        return info.isEmpty() || "json".equalsIgnoreCase(info)
                ? ModelIdRule.trimWhitespace(inner.substring(newline + 1))
                : trimmed;
    }

    private static boolean equalScalar(JsonNode a, JsonNode b) {
        return a.isNumber() && b.isNumber()
                ? a.decimalValue().compareTo(b.decimalValue()) == 0
                : a.equals(b);
    }

    private static void validateInstance(JsonNode value, JsonNode schema, String pointer) {
        String type = primaryType(schema.get("type"), pointer);
        if (value.isNull()) {
            if (!"null".equals(type) && !schema.get("type").isArray())
                throw invalid(pointer, "unexpected null");
        } else {
            boolean valid;
            switch (type) {
                case "object":
                    valid = value.isObject();
                    break;
                case "array":
                    valid = value.isArray();
                    break;
                case "string":
                    valid = value.isTextual();
                    break;
                case "boolean":
                    valid = value.isBoolean();
                    break;
                case "number":
                    valid = value.isNumber();
                    break;
                case "integer":
                    valid =
                            value.isNumber()
                                    && value.decimalValue().stripTrailingZeros().scale() <= 0;
                    break;
                default:
                    valid = false;
            }
            if (!valid) throw invalid(pointer, "answer does not match the expected type");
        }
        if (schema.has("enum")) {
            boolean found = false;
            for (JsonNode candidate : schema.get("enum"))
                if (equalScalar(candidate, value)) {
                    found = true;
                    break;
                }
            if (!found) throw invalid(pointer, "answer does not match the permitted values");
        }
        if (schema.has("const") && !equalScalar(schema.get("const"), value))
            throw invalid(pointer, "answer does not match const");
        if (value.isObject()) {
            JsonNode properties = schema.get("properties");
            if (value.size() != properties.size())
                throw invalid(pointer, "answer fields differ from schema");
            for (Iterator<Map.Entry<String, JsonNode>> fields = properties.fields();
                    fields.hasNext(); ) {
                Map.Entry<String, JsonNode> field = fields.next();
                JsonNode actual = value.get(field.getKey());
                if (actual == null) throw invalid(pointer, "missing required property");
                validateInstance(
                        actual,
                        field.getValue(),
                        pointer + "/" + field.getKey().replace("~", "~0").replace("/", "~1"));
            }
        } else if (value.isArray()) {
            size(value.size(), schema, "minItems", "maxItems", pointer);
            for (int i = 0; i < value.size(); i++)
                validateInstance(value.get(i), schema.get("items"), pointer + "/" + i);
        } else if (value.isTextual()) {
            String string = value.textValue();
            size(
                    string.codePointCount(0, string.length()),
                    schema,
                    "minLength",
                    "maxLength",
                    pointer);
            if (schema.has("format") && !matchesFormat(string, schema.get("format").textValue()))
                throw invalid(pointer, "answer has invalid string format");
        } else if (value.isNumber()) {
            BigDecimal numeric = value.decimalValue();
            if (schema.has("minimum") && numeric.compareTo(schema.get("minimum").decimalValue()) < 0
                    || schema.has("maximum")
                            && numeric.compareTo(schema.get("maximum").decimalValue()) > 0)
                throw invalid(pointer, "answer exceeds numeric bounds");
        }
    }

    private static void size(int size, JsonNode schema, String min, String max, String pointer) {
        if (size < count(schema.get(min), pointer, 0)
                || size > count(schema.get(max), pointer, Long.MAX_VALUE))
            throw invalid(pointer, "answer exceeds size bounds");
    }

    private static final Pattern CLOCK =
            Pattern.compile(
                    "(?:[0-9]|[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](?:[.,][0-9]+)?(?:Z|[+-](?:[01][0-9]|2[0-4]):(?:[0-5][0-9]|60))");
    private static final Pattern UUID =
            Pattern.compile("[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}");

    private static boolean matchesFormat(String text, String format) {
        switch (format) {
            case "uuid":
                return UUID.matcher(text).matches();
            case "time":
                return CLOCK.matcher(text).matches();
            case "date":
                return validDate(text);
            case "date-time":
                return text.length() > 11
                        && text.charAt(10) == 'T'
                        && validDate(text.substring(0, 10))
                        && CLOCK.matcher(text.substring(11)).matches();
            default:
                return false;
        }
    }

    private static boolean validDate(String text) {
        if (text.length() != 10 || !text.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) return false;
        try {
            LocalDate.parse(text);
            return true;
        } catch (DateTimeException invalidDate) {
            return false;
        }
    }
}
