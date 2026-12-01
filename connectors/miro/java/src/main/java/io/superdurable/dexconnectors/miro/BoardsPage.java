// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** A page of board identities with offsets. */
public final class BoardsPage {
    /** Board identities in provider order. */
    public final List<BoardMetadata> boards;
    /** Zero-based page start. */
    public final long offset;
    /** Total number of matching boards. */
    public final long total;

    /**
     * Construct this value from its Miro fields.
     *
     * @param boards Board identities in provider order.
     * @param offset Zero-based page start.
     * @param total Total number of matching boards.
     */
    @JsonCreator
    public BoardsPage(
            @JsonProperty("boards") List<BoardMetadata> boards,
            @JsonProperty("offset") long offset,
            @JsonProperty("total") long total) {
        this.boards = boards == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(boards));
        this.offset = offset;
        this.total = total;
    }
}
