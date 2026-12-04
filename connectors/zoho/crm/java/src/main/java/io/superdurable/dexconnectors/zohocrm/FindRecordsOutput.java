// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** An ordered page of search results. */
public final class FindRecordsOutput {
    /** Module API name. */
    public final String module;
    /** Results in the requested order. */
    public final List<ZohoRecord> records;
    /** Offset for the following page, or zero on the last page. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final int nextOffset;

    /**
     * Construct this value from its record fields.
     *
     * @param module Module API name.
     * @param records Results in the requested order.
     * @param nextOffset Offset for the following page, or zero on the last page.
     */
    @JsonCreator
    public FindRecordsOutput(
            @JsonProperty("module") String module,
            @JsonProperty("records") List<ZohoRecord> records,
            @JsonProperty("nextOffset") int nextOffset) {
        this.module = module == null ? "" : module;
        this.records = records == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(records));
        this.nextOffset = nextOffset;
    }
}
