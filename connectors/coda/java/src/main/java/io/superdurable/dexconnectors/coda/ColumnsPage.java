// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** One page of column identities. */
public final class ColumnsPage {
    /** Provider identities in page order. */
    public final List<Column> items;

    /** Opaque next page token. Blank marks the final page. */
    public final String nextPageToken;

    /** Construct the value used by Dex. */
    @JsonCreator
    public ColumnsPage(
            @JsonProperty("items") List<Column> items,
            @JsonProperty("nextPageToken") String nextPageToken) {
        this.items = items;
        this.nextPageToken = nextPageToken;
    }
}
