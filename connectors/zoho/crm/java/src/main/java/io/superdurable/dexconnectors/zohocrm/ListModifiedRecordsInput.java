// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Read a page of changed records after a timestamp or prior cursor. */
public final class ListModifiedRecordsInput {
    /** Module API name. */
    public final String module;
    /** Field API names or lookup paths. Modified_Time is always selected. */
    public final List<String> fields;
    /** RFC 3339 date and time from which to start. Blank when a cursor is supplied. */
    public final String modifiedSince;
    /** Cursor returned by the previous page. Blank when a timestamp is supplied. */
    public final String cursor;
    /** Page size from 1 to 200, or zero for 100. */
    public final int limit;

    /**
     * Construct the query input.
     *
     * @param module Module API name.
     * @param fields Field API names or lookup paths. Modified_Time is always selected.
     * @param modifiedSince RFC 3339 date and time from which to start. Blank when a cursor is supplied.
     * @param cursor Cursor returned by the previous page. Blank when a timestamp is supplied.
     * @param limit Page size from 1 to 200, or zero for 100.
     */
    @JsonCreator
    public ListModifiedRecordsInput(
            @JsonProperty("module") String module,
            @JsonProperty("fields") List<String> fields,
            @JsonProperty("modifiedSince") String modifiedSince,
            @JsonProperty("cursor") String cursor,
            @JsonProperty("limit") int limit) {
        this.module = module == null ? "" : module;
        this.fields = fields == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(fields));
        this.modifiedSince = modifiedSince == null ? "" : modifiedSince;
        this.cursor = cursor == null ? "" : cursor;
        this.limit = limit;
    }
}
