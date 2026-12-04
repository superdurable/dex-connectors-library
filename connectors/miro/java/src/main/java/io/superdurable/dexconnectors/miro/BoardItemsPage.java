// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** A page of items with a continuation cursor. */
public final class BoardItemsPage {
    /** Items in provider order. */
    public final List<BoardItemMetadata> items;
    /** The next page cursor, or blank at the end. */
    public final String cursor;

    /**
     * Construct this value from its Miro fields.
     *
     * @param items Items in provider order.
     * @param cursor The next page cursor, or blank at the end.
     */
    @JsonCreator
    public BoardItemsPage(
            @JsonProperty("items") List<BoardItemMetadata> items,
            @JsonProperty("cursor") String cursor) {
        this.items = items == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(items));
        this.cursor = cursor == null ? "" : cursor;
    }
}
