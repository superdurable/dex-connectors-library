// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Sort order for COQL results. */
public final class RecordSort {
    /** Field API name or lookup path used for sorting. */
    public final String field;
    /** True to order the chosen field in descending order. */
    public final boolean isDescending;

    /**
     * Construct the query input.
     *
     * @param field Field API name or lookup path used for sorting.
     * @param isDescending True to order the chosen field in descending order.
     */
    @JsonCreator
    public RecordSort(
            @JsonProperty("field") String field,
            @JsonProperty("isDescending") boolean isDescending) {
        this.field = field == null ? "" : field;
        this.isDescending = isDescending;
    }
}
