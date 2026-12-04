// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Plain-text rendering of top-level blocks within the requested bounds. */
public final class PageContent {
    /** Rendered content, one line per rendered block. */
    public final String text;
    /** Number of top-level blocks read. */
    public final int blockCount;
    /** Whether there were more blocks after the block bound was reached. */
    public final boolean hasMoreBlocks;
    /** Whether text exceeded the Unicode character limit. */
    public final boolean textTruncated;
    /** Count of top-level blocks with children. */
    public final int nestedBlockCount;
    /** Count of blocks without a readable text rendition. */
    public final int skippedBlockCount;

    /** Restore the content text and counters. */
    @JsonCreator
    public PageContent(@JsonProperty("text") String text, @JsonProperty("blockCount") int blockCount,
            @JsonProperty("hasMoreBlocks") boolean hasMoreBlocks, @JsonProperty("textTruncated") boolean textTruncated,
            @JsonProperty("nestedBlockCount") int nestedBlockCount, @JsonProperty("skippedBlockCount") int skippedBlockCount) {
        this.text = text;
        this.blockCount = blockCount;
        this.hasMoreBlocks = hasMoreBlocks;
        this.textTruncated = textTruncated;
        this.nestedBlockCount = nestedBlockCount;
        this.skippedBlockCount = skippedBlockCount;
    }

    static PageContent empty() { return new PageContent("", 0, false, false, 0, 0); }
}
