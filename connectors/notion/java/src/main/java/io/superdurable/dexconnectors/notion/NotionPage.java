// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

/** Page and its visible property values. A database row is a page parented by a data source. */
public final class NotionPage {
    /** Canonical page ID. */
    public final String id;
    /** Provider link, when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String url;
    /** Plain-text page title. */
    public final String title;
    /** Containing Notion object. */
    public final NotionParent parent;
    /** Provider creation time, when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String createdTime;
    /** Provider last edit time, when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String lastEditedTime;
    /** Whether the page is in the trash. */
    public final boolean inTrash;
    /** Whether the page is archived. */
    public final boolean archived;
    /** Visible properties indexed by name. */
    public final Map<String, NotionPageProperty> properties;

    /** Restore an immutable page projection. */
    @JsonCreator
    public NotionPage(@JsonProperty("id") String id, @JsonProperty("url") String url,
            @JsonProperty("title") String title, @JsonProperty("parent") NotionParent parent,
            @JsonProperty("createdTime") String createdTime, @JsonProperty("lastEditedTime") String lastEditedTime,
            @JsonProperty("inTrash") boolean inTrash, @JsonProperty("archived") boolean archived,
            @JsonProperty("properties") Map<String, NotionPageProperty> properties) {
        this.id = id;
        this.url = url;
        this.title = title;
        this.parent = parent;
        this.createdTime = createdTime;
        this.lastEditedTime = lastEditedTime;
        this.inTrash = inTrash;
        this.archived = archived;
        this.properties = properties == null ? Collections.emptyMap()
                : Collections.unmodifiableMap(new LinkedHashMap<>(properties));
    }

    static NotionPage empty() {
        return new NotionPage("", "", "", new NotionParent("", "", ""), "", "", false, false, Collections.emptyMap());
    }
}
