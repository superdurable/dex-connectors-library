// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.BooleanNode;
import com.fasterxml.jackson.databind.node.DoubleNode;
import com.fasterxml.jackson.databind.node.NullNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.fasterxml.jackson.databind.node.TextNode;
import java.net.InetAddress;
import java.net.URI;
import java.net.UnknownHostException;
import java.nio.charset.StandardCharsets;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.function.Predicate;
import java.util.regex.Pattern;
import static io.superdurable.dexconnectors.notion.NotionRecords.*;

final class PropertyValuesEncoder {
    private static final int MAX_ITEMS = 100;
    private static final int MAX_RICH_TEXT_UNITS = 2000;
    private static final Pattern TIME_ZONE = Pattern.compile("[A-Za-z][A-Za-z0-9_+-]*(/[A-Za-z0-9_+-]+){0,3}");
    private static final String EMAIL_SPECIALS = "()<>[]:;@\\,\"";

    private PropertyValuesEncoder() {}

    static ObjectNode properties(Map<String, PropertyValue> values) {
        if (values.size() > MAX_ITEMS) throw new IllegalArgumentException("Set at most 100 Notion properties");
        for (String name : values.keySet()) {
            if (!validPropertyName(name) || !oneLine(name))
                throw new IllegalArgumentException("Use Notion property names without surrounding spaces or line breaks");
        }
        ObjectNode encoded = NotionClient.JSON.createObjectNode();
        new TreeMap<>(values).forEach((name, value) -> encoded.set(name, property(value)));
        return encoded;
    }

    private static ObjectNode property(PropertyValue raw) {
        if (raw == null) throw new IllegalArgumentException("A Notion property value is required");
        Field field = Field.forType(raw.type);
        validateOwnedField(raw, field);
        JsonNode value;
        switch (field) {
            case TEXT:
                value = richText(raw.text, 20_000);
                break;
            case NUMBER:
                if (raw.number != null && !Double.isFinite(raw.number))
                    throw new IllegalArgumentException("A Notion number must be finite");
                value = raw.number == null ? NullNode.instance : DoubleNode.valueOf(raw.number);
                break;
            case CHECKBOX:
                if (raw.checkbox == null) throw new IllegalArgumentException("A checkbox needs true or false");
                value = BooleanNode.valueOf(raw.checkbox);
                break;
            case OPTION:
                value = "select".equals(raw.type) && raw.option.isEmpty() ? NullNode.instance
                        : NotionClient.JSON.createObjectNode().put("name", optionName(raw.option));
                break;
            case OPTIONS:
                value = options(raw.options);
                break;
            case DATE:
                value = raw.date == null ? NullNode.instance : date(raw.date);
                break;
            case URL:
                value = nullableText(raw.url, PropertyValuesEncoder::isAbsoluteUrl);
                break;
            case EMAIL:
                value = nullableText(raw.email, PropertyValuesEncoder::isEmail);
                break;
            case PHONE:
                value = nullableText(raw.phoneNumber, phone -> oneLine(phone) && runeCount(phone) <= 200);
                break;
            case USERS:
                value = references(raw.userIds, true);
                break;
            case PAGES:
                value = references(raw.pageIds, false);
                break;
            default:
                throw new AssertionError(field);
        }
        return NotionClient.JSON.createObjectNode().set(raw.type, value);
    }

    private static void validateOwnedField(PropertyValue value, Field field) {
        if (field != Field.TEXT && !value.text.isEmpty()
                || field != Field.NUMBER && value.number != null
                || field != Field.CHECKBOX && value.checkbox != null
                || field != Field.OPTION && !value.option.isEmpty()
                || field != Field.OPTIONS && !value.options.isEmpty()
                || field != Field.DATE && value.date != null
                || field != Field.URL && !value.url.isEmpty()
                || field != Field.EMAIL && !value.email.isEmpty()
                || field != Field.PHONE && !value.phoneNumber.isEmpty()
                || field != Field.USERS && !value.userIds.isEmpty()
                || field != Field.PAGES && !value.pageIds.isEmpty())
            throw new IllegalArgumentException("Set only the value field that matches the Notion property type");
    }

    static ArrayNode richText(String text, int maximumCharacters) {
        if (runeCount(text) > maximumCharacters)
            throw new IllegalArgumentException("Notion plain text exceeds the character limit");
        ArrayNode chunks = NotionClient.JSON.createArrayNode();
        int start = 0;
        for (int offset = 0; offset < text.length();) {
            int codePoint = text.codePointAt(offset);
            if (codePoint >= Character.MIN_SURROGATE && codePoint <= Character.MAX_SURROGATE)
                throw new IllegalArgumentException("Notion text must contain valid Unicode");
            int width = Character.charCount(codePoint);
            if (offset - start + width > MAX_RICH_TEXT_UNITS) {
                addText(chunks, text.substring(start, offset));
                start = offset;
            }
            offset += width;
        }
        if (start < text.length()) addText(chunks, text.substring(start));
        return chunks;
    }

    private static void addText(ArrayNode chunks, String content) {
        if (chunks.size() >= MAX_ITEMS) throw new IllegalArgumentException("Too many Notion rich text objects");
        chunks.addObject().put("type", "text").putObject("text").put("content", content);
    }

    private static ArrayNode options(List<String> names) {
        if (names.size() > MAX_ITEMS) throw new IllegalArgumentException("Notion accepts at most 100 options");
        ArrayNode encoded = NotionClient.JSON.createArrayNode();
        Set<String> seen = new HashSet<>();
        for (String input : names) {
            String name = optionName(input);
            if (!seen.add(name)) throw new IllegalArgumentException("Notion options must be distinct");
            encoded.addObject().put("name", name);
        }
        return encoded;
    }

    private static String optionName(String value) {
        String name = trim(value);
        if (name.isEmpty() || runeCount(name) > 100 || !oneLine(name) || name.indexOf(',') >= 0)
            throw new IllegalArgumentException("Use a one-line Notion option name without commas");
        return name;
    }

    private static ObjectNode date(DateRange value) {
        ObjectNode encoded = NotionClient.JSON.createObjectNode().put("start", dateText(value.start));
        if (!trim(value.end).isEmpty()) encoded.put("end", dateText(value.end));
        String zone = trim(value.timeZone);
        if (!zone.isEmpty()) {
            if (zone.length() > 64 || !TIME_ZONE.matcher(zone).matches())
                throw new IllegalArgumentException("Use an IANA time zone such as America/Los_Angeles");
            encoded.put("time_zone", zone);
        }
        return encoded;
    }

    private static JsonNode nullableText(String raw, Predicate<String> validator) {
        if (raw.isEmpty()) return NullNode.instance;
        String text = trim(raw);
        if (!validator.test(text)) throw new IllegalArgumentException("Invalid Notion text property value");
        return TextNode.valueOf(text);
    }

    private static boolean isAbsoluteUrl(String text) {
        if (bytes(text) > 2000) return false;
        URI uri = URI.create(text);
        String authority = uri.getRawAuthority();
        if (!uri.isAbsolute() || authority == null) return false;
        String hostAndPort = authority.substring(authority.lastIndexOf('@') + 1);
        if (hostAndPort.startsWith("[")) {
            int close = hostAndPort.indexOf(']');
            return close > 1 && goodPort(hostAndPort.substring(close + 1));
        }
        int colon = hostAndPort.indexOf(':');
        return colon < 0 ? !hostAndPort.isEmpty() : colon > 0 && goodPort(hostAndPort.substring(colon));
    }

    private static boolean goodPort(String suffix) {
        return suffix.isEmpty() || suffix.matches(":[0-9]*");
    }

    private static boolean isEmail(String text) {
        int separator = text.indexOf('@');
        if (bytes(text) > 200 || separator <= 0 || !dotAtom(text.substring(0, separator))) return false;
        String domain = text.substring(separator + 1);
        if (domain.startsWith("[") && domain.endsWith("]"))
            return addressLiteral(domain.substring(1, domain.length() - 1));
        return dotAtom(domain);
    }

    private static boolean dotAtom(String text) {
        return !text.isEmpty() && !text.startsWith(".") && !text.endsWith(".") && !text.contains("..")
                && text.codePoints().allMatch(codePoint -> codePoint >= 128
                        || codePoint >= 33 && codePoint <= 126 && EMAIL_SPECIALS.indexOf(codePoint) < 0);
    }

    private static boolean addressLiteral(String text) {
        if (text.indexOf(':') >= 0 && text.matches("[A-Fa-f0-9:.]+")) {
            try {
                return InetAddress.getByName(text) != null;
            } catch (UnknownHostException invalid) {
                return false;
            }
        }
        String[] octets = text.split("\\.", -1);
        if (octets.length != 4) return false;
        for (String octet : octets)
            if (!octet.matches("0|[1-9][0-9]{0,2}") || Integer.parseInt(octet) > 255) return false;
        return true;
    }

    private static ArrayNode references(List<String> values, boolean users) {
        if (values.size() > MAX_ITEMS) throw new IllegalArgumentException("A Notion property accepts at most 100 IDs");
        ArrayNode encoded = NotionClient.JSON.createArrayNode();
        Set<String> seen = new HashSet<>();
        for (String value : values) {
            String canonical = id(value);
            if (!seen.add(canonical)) continue;
            ObjectNode reference = encoded.addObject().put("id", canonical);
            if (users) reference.put("object", "user");
        }
        return encoded;
    }

    private static int runeCount(String value) {
        return value.codePointCount(0, value.length());
    }

    private static int bytes(String value) {
        return value.getBytes(StandardCharsets.UTF_8).length;
    }

    private static boolean oneLine(String value) {
        return value.indexOf('\n') < 0 && value.indexOf('\r') < 0;
    }

    private enum Field {
        TEXT, NUMBER, CHECKBOX, OPTION, OPTIONS, DATE, URL, EMAIL, PHONE, USERS, PAGES;

        static Field forType(String type) {
            switch (type) {
                case "title": case "rich_text": return TEXT;
                case "number": return NUMBER;
                case "checkbox": return CHECKBOX;
                case "select": case "status": return OPTION;
                case "multi_select": return OPTIONS;
                case "date": return DATE;
                case "url": return URL;
                case "email": return EMAIL;
                case "phone_number": return PHONE;
                case "people": return USERS;
                case "relation": return PAGES;
                default: throw new IllegalArgumentException("This Notion property type cannot be written");
            }
        }
    }
}
