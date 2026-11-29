// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bocha;

import com.fasterxml.jackson.annotation.*;

/** Search ranked public web pages. */
public final class SearchWebInput {
    /** Public search phrase. */
    public final String query;

    /** Construct the value used by Dex. */
    @JsonCreator
    public SearchWebInput(@JsonProperty("query") String query) {
        this.query = query;
    }
}
