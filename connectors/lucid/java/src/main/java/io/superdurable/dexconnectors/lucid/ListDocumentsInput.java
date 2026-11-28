// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

import com.fasterxml.jackson.annotation.*;

/** Select a document page. */
public final class ListDocumentsInput {
    /** Opaque cursor from the previous page. Blank selects the first page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String pageToken;

    /** Construct this operation input. */
    @JsonCreator
    public ListDocumentsInput(@JsonProperty("pageToken") String pageToken) {
        this.pageToken = pageToken == null ? "" : pageToken;
    }
}
