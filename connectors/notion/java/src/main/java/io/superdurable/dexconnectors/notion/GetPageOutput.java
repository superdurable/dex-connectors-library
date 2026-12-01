// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Page metadata and its bounded plain-text content. */
public final class GetPageOutput {
    /** Page metadata and properties. */
    public final NotionPage page;
    /** Top-level content, empty when the request skips it. */
    public final PageContent content;

    /** Restore a page and its content from a Flow result. */
    @JsonCreator
    public GetPageOutput(@JsonProperty("page") NotionPage page, @JsonProperty("content") PageContent content) {
        this.page = page;
        this.content = content;
    }
}
