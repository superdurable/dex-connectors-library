// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import com.fasterxml.jackson.annotation.*;

/** Identity and display name of a Coda column. */
public final class Column {
    /** Stable Coda identifier. */
    public final String id;

    /** Provider display name. */
    public final String name;

    /** Construct the value used by Dex. */
    @JsonCreator
    public Column(@JsonProperty("id") String id, @JsonProperty("name") String name) {
        this.id = id;
        this.name = name;
    }
}
