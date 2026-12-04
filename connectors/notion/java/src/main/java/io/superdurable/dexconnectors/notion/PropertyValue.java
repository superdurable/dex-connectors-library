// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** A complete replacement value for one Notion property. Set only the field for its type. */
public final class PropertyValue {
    /** Stable ID of a Notion title property, regardless of its column name. */
    public static final String TITLE_PROPERTY_ID = "title";

    /** Notion property type, such as title, number, or multi_select. */
    public final String type;
    /** Plain title or rich text, up to 20,000 Unicode characters. */
    public final String text;
    /** Finite numeric value, including zero. */
    public final Double number;
    /** Explicit checkbox value. */
    public final Boolean checkbox;
    /** Select or existing status option name. */
    public final String option;
    /** Complete multi-select list, up to 100 option names. */
    public final List<String> options;
    /** Date or date range. Null clears the property. */
    public final DateRange date;
    /** Absolute URL with a host. */
    public final String url;
    /** One plain email address. */
    public final String email;
    /** Phone text on one line, up to 200 Unicode characters. */
    public final String phoneNumber;
    /** Complete people assignment, up to 100 Notion user IDs. */
    public final List<String> userIds;
    /** Complete relation assignment, up to 100 Notion page IDs. */
    public final List<String> pageIds;

    /** Construct a value with one type and its corresponding field. */
    @JsonCreator
    public PropertyValue(@JsonProperty("type") String type, @JsonProperty("text") String text,
            @JsonProperty("number") Double number, @JsonProperty("checkbox") Boolean checkbox,
            @JsonProperty("option") String option, @JsonProperty("options") List<String> options,
            @JsonProperty("date") DateRange date, @JsonProperty("url") String url,
            @JsonProperty("email") String email, @JsonProperty("phoneNumber") String phoneNumber,
            @JsonProperty("userIds") List<String> userIds, @JsonProperty("pageIds") List<String> pageIds) {
        this.type = NotionRecords.empty(type);
        this.text = NotionRecords.empty(text);
        this.number = number;
        this.checkbox = checkbox;
        this.option = NotionRecords.empty(option);
        this.options = copy(options);
        this.date = date;
        this.url = NotionRecords.empty(url);
        this.email = NotionRecords.empty(email);
        this.phoneNumber = NotionRecords.empty(phoneNumber);
        this.userIds = copy(userIds);
        this.pageIds = copy(pageIds);
    }

    /** Replace the title with plain text. */
    public static PropertyValue title(String value) {
        return new PropertyValue("title", value, null, null, null, null, null, null, null, null, null, null);
    }

    /** Clear a writable property that accepts an empty value. Checkbox and status require a value. */
    public static PropertyValue cleared(String type) {
        return new PropertyValue(type, null, null, null, null, null, null, null, null, null, null, null);
    }

    private static List<String> copy(List<String> values) {
        return values == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(values));
    }
}
