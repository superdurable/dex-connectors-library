// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select a page and optional limits for reading its top-level blocks. */
public final class GetPageInput {
    /** Compact or dashed page ID, or an HTTPS Notion page link. */
    public final String pageId;
    /** Read properties without loading page blocks. */
    public final boolean skipContent;
    /** Top-level blocks to read, from 1 to 500. Zero uses 100. */
    public final long maxBlocks;
    /** Unicode characters to retain in the rendered text, from 1 to 100,000. Zero uses 20,000. */
    public final long maxTextCharacters;

    /** Supply the page and the optional content bounds. */
    @JsonCreator
    public GetPageInput(@JsonProperty("pageId") String pageId, @JsonProperty("skipContent") boolean skipContent,
            @JsonProperty("maxBlocks") long maxBlocks, @JsonProperty("maxTextCharacters") long maxTextCharacters) {
        this.pageId = pageId;
        this.skipContent = skipContent;
        this.maxBlocks = maxBlocks;
        this.maxTextCharacters = maxTextCharacters;
    }
}
