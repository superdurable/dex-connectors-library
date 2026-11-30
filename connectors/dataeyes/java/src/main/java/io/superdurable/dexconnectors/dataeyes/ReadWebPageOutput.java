// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dataeyes;

import com.fasterxml.jackson.annotation.*;

/** Values returned by ReadWebPage. */
public final class ReadWebPageOutput {
    /** Page title when available. */
    public final String title;

    /** Extracted Markdown, at most 100000 UTF-8 bytes. */
    public final String markdown;

    /** Restore the output fields from the provider result. */
    @JsonCreator
    public ReadWebPageOutput(
            @JsonProperty("title") String title, @JsonProperty("markdown") String markdown) {
        this.title = title == null ? "" : title;
        this.markdown = markdown == null ? "" : markdown;
    }
}
