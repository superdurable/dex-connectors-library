// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** One option of a picklist or multi-select picklist. */
public final class PicklistValue {
    /** Value stored by the record. */
    public final String actualValue;
    /** Original display label. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String displayValue;
    /** Whether the option is retained but unavailable for new selections. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isUnused;

    /**
     * Construct this value from its record fields.
     *
     * @param actualValue Value stored by the record.
     * @param displayValue Original display label.
     * @param isUnused Whether the option is retained but unavailable for new selections.
     */
    @JsonCreator
    public PicklistValue(
            @JsonProperty("actualValue") String actualValue,
            @JsonProperty("displayValue") String displayValue,
            @JsonProperty("isUnused") boolean isUnused) {
        this.actualValue = actualValue == null ? "" : actualValue;
        this.displayValue = displayValue == null ? "" : displayValue;
        this.isUnused = isUnused;
    }
}
