// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** EstimatePage contains one estimate page and its next cursor. */
public final class EstimatePage {
    /** Estimates are the records in this page. */
    public final List<EstimateRecord> estimates;

    /** NextCursor is blank on the final page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextCursor;

    /** Construct the Harvest EstimatePage value. */
    @JsonCreator
    public EstimatePage(
            @JsonProperty("estimates") List<EstimateRecord> estimates,
            @JsonProperty("nextCursor") String nextCursor) {
        this.estimates = estimates == null ? Collections.emptyList() : estimates;
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
