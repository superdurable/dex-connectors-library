// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** An ordered page of performance metrics. */
public final class InsightsPage {
    /** Rows in provider order. */
    public final List<InsightMetrics> rows;
    /** Cursor for the next page, or blank when pagination ends. */
    public final String nextCursor;

    /**
     * Construct this value from its Meta fields.
     *
     * @param rows Rows in provider order.
     * @param nextCursor Cursor for the next page, or blank when pagination ends.
     */
    @JsonCreator
    public InsightsPage(
            @JsonProperty("rows") List<InsightMetrics> rows,
            @JsonProperty("nextCursor") String nextCursor) {
        this.rows = rows == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(rows));
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
