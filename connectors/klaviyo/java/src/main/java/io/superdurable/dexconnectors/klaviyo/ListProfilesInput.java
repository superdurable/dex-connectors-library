// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Read a bounded page, optionally filtered by exact email. */
public final class ListProfilesInput {
    /** 1–100 profiles per page. Zero requests 20. */
    public final long pageSize;

    /** Opaque cursor from the preceding page. */
    public final String cursor;

    /** Exact email filter. Blank includes all visible profiles. */
    public final String email;

    /** Construct the ListProfilesInput wire value. */
    @JsonCreator
    public ListProfilesInput(
            @JsonProperty("pageSize") long pageSize,
            @JsonProperty("cursor") String cursor,
            @JsonProperty("email") String email) {
        this.pageSize = pageSize;
        this.cursor = cursor == null ? "" : cursor;
        this.email = email == null ? "" : email;
    }
}
