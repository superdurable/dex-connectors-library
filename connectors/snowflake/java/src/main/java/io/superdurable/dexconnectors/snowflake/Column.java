// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Column metadata emitted by Snowflake. */
public final class Column {
    /** Column name or alias. */
    public final String name;

    /** Lowercase Snowflake SQL API type. */
    public final String type;

    /** Total number of digits when provided. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long precision;

    /** Fractional digits when provided. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long scale;

    /** Declared text or binary length. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long length;

    /** Whether the column permits NULL. */
    public final boolean nullable;

    /** Construct the durable wire value. */
    @JsonCreator
    public Column(
            @JsonProperty("name") String name,
            @JsonProperty("type") String type,
            @JsonProperty("precision") long precision,
            @JsonProperty("scale") long scale,
            @JsonProperty("length") long length,
            @JsonProperty("nullable") boolean nullable) {
        this.name = name;
        this.type = type;
        this.precision = precision;
        this.scale = scale;
        this.length = length;
        this.nullable = nullable;
    }
}
