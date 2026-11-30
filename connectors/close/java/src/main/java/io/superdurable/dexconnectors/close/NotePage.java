// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** NotePage contains a bounded page of note activities. */
public final class NotePage {
    /** Notes contains the returned notes. */
    public final List<Note> notes;

    /** HasMore reports whether another page exists. */
    public final boolean hasMore;

    /** Construct the NotePage value. */
    @JsonCreator
    public NotePage(
            @JsonProperty("notes") List<Note> notes, @JsonProperty("hasMore") boolean hasMore) {
        this.notes =
                notes == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(notes));
        this.hasMore = hasMore;
    }
}
