// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** DatabasesPage contains at most 100 sorted database names. */
public final class DatabasesPage {
    /** Names contains the first 100 database names. */
    public final List<String> names;

    /** HasMore indicates that another database exists after this page. */
    public final boolean hasMore;

    /** Construct the DatabasesPage wire value. */
    @JsonCreator
    public DatabasesPage(
            @JsonProperty("names") List<String> names, @JsonProperty("hasMore") boolean hasMore) {
        this.names = names == null ? Collections.emptyList() : names;
        this.hasMore = hasMore;
    }
}
