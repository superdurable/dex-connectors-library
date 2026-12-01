// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** An ordered page of changes and its next cursor. */
public final class ListModifiedRecordsOutput {
    /** Module API name. */
    public final String module;
    /** Records ordered by modification time and ID. */
    public final List<ZohoRecord> records;
    /** Whether the provider reports more records after this page. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean hasMore;
    /** Watermark after the last record or the starting cursor on an empty page. */
    public final String cursor;

    /**
     * Construct this value from its record fields.
     *
     * @param module Module API name.
     * @param records Records ordered by modification time and ID.
     * @param hasMore Whether the provider reports more records after this page.
     * @param cursor Watermark after the last record or the starting cursor on an empty page.
     */
    @JsonCreator
    public ListModifiedRecordsOutput(
            @JsonProperty("module") String module,
            @JsonProperty("records") List<ZohoRecord> records,
            @JsonProperty("hasMore") boolean hasMore,
            @JsonProperty("cursor") String cursor) {
        this.module = module == null ? "" : module;
        this.records = records == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(records));
        this.hasMore = hasMore;
        this.cursor = cursor == null ? "" : cursor;
    }
}
