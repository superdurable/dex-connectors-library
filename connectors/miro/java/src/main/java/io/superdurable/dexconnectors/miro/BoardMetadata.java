// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Board identity and title. */
public final class BoardMetadata {
    /** Miro board ID. */
    public final String id;
    /** Board title. */
    public final String name;

    /**
     * Construct this value from its Miro fields.
     *
     * @param id Miro board ID.
     * @param name Board title.
     */
    @JsonCreator
    public BoardMetadata(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
    }
}
