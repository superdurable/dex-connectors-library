// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Order Notion query rows by a property or a page timestamp. */
public final class QuerySort {
    /** Notion property name or ID. */
    public final String property;
    /** Page timestamp, either created_time or last_edited_time. */
    public final String timestamp;
    /** Ascending or descending. Blank defaults to ascending. */
    public final String direction;

    /** Supply one sort selector and an optional direction. */
    @JsonCreator
    public QuerySort(@JsonProperty("property") String property, @JsonProperty("timestamp") String timestamp,
            @JsonProperty("direction") String direction) {
        this.property = NotionRecords.empty(property);
        this.timestamp = NotionRecords.empty(timestamp);
        this.direction = NotionRecords.empty(direction);
    }
}
