// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** A typed Notion filter. Choose exactly one of property, timestamp, and, or or. */
public final class QueryFilter {
    /** Notion property name or ID. */
    public final String property;
    /** Notion property type for a property filter. */
    public final String type;
    /** Page timestamp, either created_time or last_edited_time. */
    public final String timestamp;
    /** Condition supported by the selected property type or timestamp. */
    public final String condition;
    /** Text or option-name comparison value. */
    public final String text;
    /** Numeric comparison value. */
    public final Double number;
    /** Checkbox comparison value, including false. */
    public final Boolean checkbox;
    /** Date in YYYY-MM-DD or RFC 3339 format. */
    public final String date;
    /** Notion user ID or related page ID. */
    public final String id;
    /** Match all children. Null leaves this selector unset. */
    public final List<QueryFilter> and;
    /** Match any child. Null leaves this selector unset. */
    public final List<QueryFilter> or;

    /** Supply one selector and the condition's value, if it takes one. */
    @JsonCreator
    public QueryFilter(@JsonProperty("property") String property, @JsonProperty("type") String type,
            @JsonProperty("timestamp") String timestamp, @JsonProperty("condition") String condition,
            @JsonProperty("text") String text, @JsonProperty("number") Double number,
            @JsonProperty("checkbox") Boolean checkbox, @JsonProperty("date") String date,
            @JsonProperty("id") String id, @JsonProperty("and") List<QueryFilter> and,
            @JsonProperty("or") List<QueryFilter> or) {
        this.property = NotionRecords.empty(property);
        this.type = NotionRecords.empty(type);
        this.timestamp = NotionRecords.empty(timestamp);
        this.condition = NotionRecords.empty(condition);
        this.text = NotionRecords.empty(text);
        this.number = number;
        this.checkbox = checkbox;
        this.date = NotionRecords.empty(date);
        this.id = NotionRecords.empty(id);
        this.and = immutable(and);
        this.or = immutable(or);
    }

    /** Filter a property by a text value, for example a title substring. */
    public static QueryFilter text(String property, String type, String condition, String value) {
        return new QueryFilter(property, type, null, condition, value, null, null, null, null, null, null);
    }

    /** Construct a filter that matches every condition in the list. */
    public static QueryFilter allOf(List<QueryFilter> children) {
        if (children == null) throw new IllegalArgumentException("Notion filters are required");
        return new QueryFilter(null, null, null, null, null, null, null, null, null, children, null);
    }

    /** Construct a filter that matches at least one condition in the list. */
    public static QueryFilter anyOf(List<QueryFilter> children) {
        if (children == null) throw new IllegalArgumentException("Notion filters are required");
        return new QueryFilter(null, null, null, null, null, null, null, null, null, null, children);
    }

    private static List<QueryFilter> immutable(List<QueryFilter> values) {
        return values == null ? null : Collections.unmodifiableList(new ArrayList<>(values));
    }
}
