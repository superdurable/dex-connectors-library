// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import com.fasterxml.jackson.annotation.*;

/** Typed BoardSection for Pinterest board and Pin queries. */
public final class BoardSection {
    /** Numeric Pinterest identity. */
    public final String id;

    /** Display name assigned by the owner. */
    public final String name;

    /** Construct the BoardSection value. */
    @JsonCreator
    public BoardSection(@JsonProperty("id") String id, @JsonProperty("name") String name) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
    }
}
