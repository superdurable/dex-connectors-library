// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaishou;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select a page of videos belonging to the authorized user. */
public final class ListUserVideosInput {
    /** Last photo ID from a preceding page. Blank starts at the first page. */
    public final String cursor;

    /** Construct a ListUserVideosInput from its public fields. */
    @JsonCreator
    public ListUserVideosInput(@JsonProperty("cursor") String cursor) {
        this.cursor = cursor == null ? "" : cursor;
    }
}
