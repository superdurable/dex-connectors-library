// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Typed BoardSectionsPage for Pinterest board and Pin queries. */
public final class BoardSectionsPage {
    /** Sections in provider order. */
    public final List<BoardSection> sections;

    /** Cursor for the following page, or blank on the last page. */
    public final String nextBookmark;

    /** Construct the BoardSectionsPage value. */
    @JsonCreator
    public BoardSectionsPage(
            @JsonProperty("sections") List<BoardSection> sections,
            @JsonProperty("nextBookmark") String nextBookmark) {
        this.sections =
                sections == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(sections));
        this.nextBookmark = nextBookmark == null ? "" : nextBookmark;
    }
}
