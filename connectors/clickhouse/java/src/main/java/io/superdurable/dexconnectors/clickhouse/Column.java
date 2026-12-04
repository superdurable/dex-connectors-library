// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Column describes one table column. */
public final class Column {
    /** Name is the provider column name. */
    public final String name;

    /** Type is the provider column type expression. */
    public final String type;

    /** Construct the Column wire value. */
    @JsonCreator
    public Column(@JsonProperty("name") String name, @JsonProperty("type") String type) {
        this.name = name == null ? "" : name;
        this.type = type == null ? "" : type;
    }
}
