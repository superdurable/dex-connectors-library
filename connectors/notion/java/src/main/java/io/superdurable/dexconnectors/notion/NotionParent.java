// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** The object containing a Notion page or data source. */
public final class NotionParent {
    /** Notion parent type. Notion can introduce new types. */
    public final String type;
    /** Parent ID when the type has a corresponding ID. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String id;
    /** The database containing a parent data source. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String databaseId;

    /** Restore the parent fields returned by Notion. */
    @JsonCreator
    public NotionParent(@JsonProperty("type") String type, @JsonProperty("id") String id,
            @JsonProperty("databaseId") String databaseId) {
        this.type = NotionRecords.empty(type);
        this.id = NotionRecords.empty(id);
        this.databaseId = NotionRecords.empty(databaseId);
    }
}
