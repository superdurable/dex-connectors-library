// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Typed PinsPage for Pinterest board and Pin queries. */
public final class PinsPage {
    /** Pins in provider order. */
    public final List<Pin> pins;

    /** Cursor for the following page, or blank on the last page. */
    public final String nextBookmark;

    /** Construct the PinsPage value. */
    @JsonCreator
    public PinsPage(
            @JsonProperty("pins") List<Pin> pins,
            @JsonProperty("nextBookmark") String nextBookmark) {
        this.pins =
                pins == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(pins));
        this.nextBookmark = nextBookmark == null ? "" : nextBookmark;
    }
}
