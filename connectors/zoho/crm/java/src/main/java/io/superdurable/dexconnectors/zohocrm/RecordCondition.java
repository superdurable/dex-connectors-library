// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** One typed COQL condition. */
public final class RecordCondition {
    /** Field API name or lookup path with at most two joins. */
    public final String field;
    /** COQL comparator such as =, in, or is null. */
    public final String operator;
    /** Value to compare, or null for is null and is not null. */
    public final CoqlValue value;

    /**
     * Construct the query input.
     *
     * @param field Field API name or lookup path with at most two joins.
     * @param operator COQL comparator such as =, in, or is null.
     * @param value Value to compare, or null for is null and is not null.
     */
    @JsonCreator
    public RecordCondition(
            @JsonProperty("field") String field,
            @JsonProperty("operator") String operator,
            @JsonProperty("value") CoqlValue value) {
        this.field = field == null ? "" : field;
        this.operator = operator == null ? "" : operator;
        this.value = value;
    }
}
