// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Typed property projection from a page, including an optional computed value. */
public final class NotionPageProperty {
    /** Notion's property ID. */
    public final String id;
    /** Notion property type. Unknown types keep their type name. */
    public final String type;
    /** Plain-text display value. */
    public final String plainText;
    /** Whether returned items omit entries. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean truncated;
    /** Text or computed text. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String text;
    /** Number, including a computed number. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Double number;
    /** Boolean, including a computed boolean. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Boolean checkbox;
    /** Selected option name. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String option;
    /** Selected option names. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> options;
    /** Date or date range. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final DateRange date;
    /** URL value. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String url;
    /** Email value. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String email;
    /** Phone number value. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String phoneNumber;
    /** IDs of users represented by this property. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> userIds;
    /** Related page IDs. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> pageIds;

    /** Restore an immutable property projection from its typed fields. */
    @JsonCreator
    public NotionPageProperty(@JsonProperty("id") String id, @JsonProperty("type") String type,
            @JsonProperty("plainText") String plainText, @JsonProperty("truncated") boolean truncated,
            @JsonProperty("text") String text, @JsonProperty("number") Double number,
            @JsonProperty("checkbox") Boolean checkbox, @JsonProperty("option") String option,
            @JsonProperty("options") List<String> options, @JsonProperty("date") DateRange date,
            @JsonProperty("url") String url, @JsonProperty("email") String email,
            @JsonProperty("phoneNumber") String phoneNumber, @JsonProperty("userIds") List<String> userIds,
            @JsonProperty("pageIds") List<String> pageIds) {
        this.id = id;
        this.type = type;
        this.plainText = plainText;
        this.truncated = truncated;
        this.text = text;
        this.number = number;
        this.checkbox = checkbox;
        this.option = option;
        this.options = copy(options);
        this.date = date;
        this.url = url;
        this.email = email;
        this.phoneNumber = phoneNumber;
        this.userIds = copy(userIds);
        this.pageIds = copy(pageIds);
    }

    private static List<String> copy(List<String> stable) {
        return stable == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(stable));
    }
}
