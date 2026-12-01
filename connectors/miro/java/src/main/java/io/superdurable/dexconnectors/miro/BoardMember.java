// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Member identity and role. */
public final class BoardMember {
    /** Stable board member ID. */
    public final String id;
    /** Miro board role. */
    public final String role;

    /**
     * Construct this value from its Miro fields.
     *
     * @param id Stable board member ID.
     * @param role Miro board role.
     */
    @JsonCreator
    public BoardMember(
            @JsonProperty("id") String id,
            @JsonProperty("role") String role) {
        this.id = id == null ? "" : id;
        this.role = role == null ? "" : role;
    }
}
