// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** A shared Notion page or data source in the search results. */
public final class SearchMatch {
    /** Notion type, page or data_source. */
    public final String objectType;
    /** Canonical Notion ID. */
    public final String id;
    /** Plain-text title. */
    public final String title;
    /** Provider link when Notion includes it. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String url;
    /** Containing Notion object. */
    public final NotionParent parent;
    /** Notion's RFC 3339 last edit time, when present. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String lastEditedTime;
    /** Whether this object is in the trash. */
    public final boolean inTrash;

    /** Restore one result with its optional link and last edit time. */
    @JsonCreator
    public SearchMatch(@JsonProperty("objectType") String objectType, @JsonProperty("id") String id,
            @JsonProperty("title") String title, @JsonProperty("url") String url,
            @JsonProperty("parent") NotionParent parent, @JsonProperty("lastEditedTime") String lastEditedTime,
            @JsonProperty("inTrash") boolean inTrash) {
        this.objectType = objectType;
        this.id = id;
        this.title = title;
        this.url = url;
        this.parent = parent;
        this.lastEditedTime = lastEditedTime;
        this.inTrash = inTrash;
    }
}
