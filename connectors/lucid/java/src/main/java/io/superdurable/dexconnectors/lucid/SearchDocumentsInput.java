// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

import com.fasterxml.jackson.annotation.*;

/** Select a page of keyword matches. */
public final class SearchDocumentsInput {
    /** Search terms of one to 400 characters after trimming. */
    public final String keywords;

    /** Opaque cursor from the previous search page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String pageToken;

    /** Construct this operation input. */
    @JsonCreator
    public SearchDocumentsInput(
            @JsonProperty("keywords") String keywords,
            @JsonProperty("pageToken") String pageToken) {
        this.keywords = keywords == null ? "" : keywords;
        this.pageToken = pageToken == null ? "" : pageToken;
    }
}
