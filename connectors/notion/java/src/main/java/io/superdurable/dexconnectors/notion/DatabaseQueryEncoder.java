// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.BooleanNode;
import com.fasterxml.jackson.databind.node.DoubleNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.fasterxml.jackson.databind.node.TextNode;
import java.util.List;
import static io.superdurable.dexconnectors.notion.NotionRecords.*;

final class DatabaseQueryEncoder {
    private DatabaseQueryEncoder() {}

    static ObjectNode filter(QueryFilter filter) {
        return new FilterEncoder().node(filter, 0);
    }

    static ArrayNode sorts(List<QuerySort> sorts) {
        if (sorts.size() > 10) throw new IllegalArgumentException("A Notion query accepts at most ten sort criteria");
        ArrayNode encoded = NotionClient.JSON.createArrayNode();
        for (QuerySort sort : sorts) {
            if (sort == null || sort.property.isEmpty() == sort.timestamp.isEmpty())
                throw new IllegalArgumentException("A Notion sort sets one property or timestamp");
            String direction = sort.direction.isEmpty() ? "ascending" : sort.direction;
            if (!"ascending".equals(direction) && !"descending".equals(direction))
                throw new IllegalArgumentException("A Notion sort direction is ascending or descending");
            if (validPropertyName(sort.property)) encoded.addObject().put("property", sort.property).put("direction", direction);
            else if (isTimestamp(sort.timestamp)) encoded.addObject().put("timestamp", sort.timestamp).put("direction", direction);
            else throw new IllegalArgumentException("Use a valid Notion sort property or timestamp");
        }
        return encoded;
    }

    private static boolean isTimestamp(String name) {
        return "created_time".equals(name) || "last_edited_time".equals(name);
    }

    private static final class FilterEncoder {
        private static final int MAX_CONDITIONS = 100;
        private static final int MAX_NESTING = 2;
        private int conditions;

        ObjectNode node(QueryFilter filter, int depth) {
            if (filter == null) throw new IllegalArgumentException("A Notion filter is required");
            boolean property = !filter.property.isEmpty();
            boolean timestamp = !filter.timestamp.isEmpty();
            boolean and = filter.and != null;
            boolean or = filter.or != null;
            if (count(property, timestamp, and, or) != 1)
                throw new IllegalArgumentException("A Notion filter sets one of property, timestamp, and, or or");
            int supplied = count(!filter.text.isEmpty(), filter.number != null, filter.checkbox != null,
                    !filter.date.isEmpty(), !filter.id.isEmpty());
            if (and || or) return compound(filter, depth, supplied);
            if (++conditions > MAX_CONDITIONS)
                throw new IllegalArgumentException("A Notion query accepts at most 100 filter conditions");
            if (timestamp && (!isTimestamp(filter.timestamp) || !filter.type.isEmpty()))
                throw new IllegalArgumentException("A timestamp filter sets a timestamp without a property type");
            if (property && !validPropertyName(filter.property))
                throw new IllegalArgumentException("Use a Notion property name or ID without surrounding spaces");
            Family family = timestamp ? Family.TIMESTAMP : Family.forProperty(filter.type);
            ObjectNode node = NotionClient.JSON.createObjectNode()
                    .put(timestamp ? "timestamp" : "property", timestamp ? filter.timestamp : filter.property);
            node.putObject(timestamp ? filter.timestamp : filter.type)
                    .set(filter.condition, conditionValue(family, filter, supplied));
            return node;
        }

        private ObjectNode compound(QueryFilter filter, int depth, int supplied) {
            List<QueryFilter> children = filter.and == null ? filter.or : filter.and;
            if (depth >= MAX_NESTING || children.isEmpty() || children.size() > MAX_CONDITIONS
                    || supplied != 0 || !filter.condition.isEmpty() || !filter.type.isEmpty())
                throw new IllegalArgumentException("Invalid Notion compound filter");
            ObjectNode result = NotionClient.JSON.createObjectNode();
            ArrayNode filters = result.putArray(filter.and == null ? "or" : "and");
            for (QueryFilter child : children) filters.add(node(child, depth + 1));
            return result;
        }

        private static JsonNode conditionValue(Family family, QueryFilter filter, int supplied) {
            ValueType value = family.valueType(filter.condition);
            if (supplied == 0) {
                if (value == ValueType.FLAG) return BooleanNode.TRUE;
                if (value == ValueType.RELATIVE) return NotionClient.JSON.createObjectNode();
            }
            if (supplied == 1) {
                switch (value) {
                    case TEXT:
                        if (!trim(filter.text).isEmpty() && filter.text.codePointCount(0, filter.text.length()) <= 2000)
                            return TextNode.valueOf(filter.text);
                        break;
                    case NUMBER:
                        if (filter.number != null && Double.isFinite(filter.number)) return DoubleNode.valueOf(filter.number);
                        break;
                    case BOOLEAN:
                        if (filter.checkbox != null) return BooleanNode.valueOf(filter.checkbox);
                        break;
                    case DATE:
                        if (!filter.date.isEmpty()) return TextNode.valueOf(dateText(filter.date));
                        break;
                    case ID:
                        if (!filter.id.isEmpty()) return TextNode.valueOf(id(filter.id));
                        break;
                    default:
                        break;
                }
            }
            throw new IllegalArgumentException("Invalid Notion filter condition or value");
        }

        private static int count(boolean... supplied) {
            int count = 0;
            for (boolean present : supplied) if (present) count++;
            return count;
        }
    }

    private enum ValueType { TEXT, NUMBER, BOOLEAN, DATE, ID, FLAG, RELATIVE, UNSUPPORTED }

    private enum Family {
        TEXT, NUMBER, UNIQUE_ID, BOOLEAN, SELECT, MULTI_SELECT, REFERENCE, DATE, TIMESTAMP, FILES;

        static Family forProperty(String type) {
            switch (type) {
                case "title": case "rich_text": case "url": case "email": case "phone_number": return TEXT;
                case "number": return NUMBER;
                case "unique_id": return UNIQUE_ID;
                case "checkbox": return BOOLEAN;
                case "select": case "status": return SELECT;
                case "multi_select": return MULTI_SELECT;
                case "people": case "relation": case "created_by": case "last_edited_by": return REFERENCE;
                case "date": case "created_time": case "last_edited_time": return DATE;
                case "files": return FILES;
                default: throw new IllegalArgumentException("Unsupported Notion filter property type");
            }
        }

        ValueType valueType(String condition) {
            switch (condition) {
                case "is_empty": case "is_not_empty":
                    if (this != UNIQUE_ID && this != BOOLEAN && this != TIMESTAMP) return ValueType.FLAG;
                    break;
                case "equals":
                    if (this == DATE || this == TIMESTAMP) return ValueType.DATE;
                    return equality();
                case "does_not_equal":
                    return equality();
                case "contains": case "does_not_contain":
                    if (this == TEXT || this == MULTI_SELECT) return ValueType.TEXT;
                    if (this == REFERENCE) return ValueType.ID;
                    break;
                case "starts_with": case "ends_with":
                    if (this == TEXT) return ValueType.TEXT;
                    break;
                case "greater_than": case "less_than": case "greater_than_or_equal_to": case "less_than_or_equal_to":
                    if (this == NUMBER || this == UNIQUE_ID) return ValueType.NUMBER;
                    break;
                case "before": case "after": case "on_or_before": case "on_or_after":
                    if (this == DATE || this == TIMESTAMP) return ValueType.DATE;
                    break;
                case "past_week": case "past_month": case "past_year":
                case "next_week": case "next_month": case "next_year": case "this_week":
                    if (this == DATE || this == TIMESTAMP) return ValueType.RELATIVE;
                    break;
                default:
                    break;
            }
            return ValueType.UNSUPPORTED;
        }

        private ValueType equality() {
            switch (this) {
                case TEXT: case SELECT: return ValueType.TEXT;
                case NUMBER: case UNIQUE_ID: return ValueType.NUMBER;
                case BOOLEAN: return ValueType.BOOLEAN;
                default: return ValueType.UNSUPPORTED;
            }
        }
    }
}
