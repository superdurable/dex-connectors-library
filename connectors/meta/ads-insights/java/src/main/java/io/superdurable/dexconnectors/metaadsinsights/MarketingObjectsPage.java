// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** An ordered collection page from Meta. */
public final class MarketingObjectsPage {
    /** Object metadata in provider order. */
    public final List<AdMetadata> objects;
    /** Cursor for the next page, or blank when pagination ends. */
    public final String nextCursor;

    /**
     * Construct this value from its Meta fields.
     *
     * @param objects Object metadata in provider order.
     * @param nextCursor Cursor for the next page, or blank when pagination ends.
     */
    @JsonCreator
    public MarketingObjectsPage(
            @JsonProperty("objects") List<AdMetadata> objects,
            @JsonProperty("nextCursor") String nextCursor) {
        this.objects = objects == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(objects));
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
