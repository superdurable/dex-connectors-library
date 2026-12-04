// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** One page of title matches in Notion's order. */
public final class SearchOutput {
    /** Matched pages and data sources. */
    public final List<SearchMatch> matches;
    /** Continuation cursor when Notion has another page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextCursor;
    /** Whether the provider reported more results. */
    public final boolean hasMore;

    /** Restore an immutable result page. */
    @JsonCreator
    public SearchOutput(@JsonProperty("matches") List<SearchMatch> matches,
            @JsonProperty("nextCursor") String nextCursor, @JsonProperty("hasMore") boolean hasMore) {
        this.matches = matches == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(matches));
        this.nextCursor = NotionRecords.empty(nextCursor);
        this.hasMore = hasMore;
    }
}
