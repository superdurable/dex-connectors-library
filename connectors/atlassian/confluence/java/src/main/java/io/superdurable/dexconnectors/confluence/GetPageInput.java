// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Read one page and convert its body. */
public final class GetPageInput {
    /** Numeric Confluence page ID. */
    public final String pageId;
    /** Source storage or atlas_doc_format. Blank reads storage. */
    public final String bodyRepresentation;
    /** Output markdown or plainText. Blank returns Markdown. */
    public final String bodyFormat;
    /** Maximum output characters from 1 to 131072. Zero selects 32768. */
    public final int maxBodyCharacters;

    /** Construct this value from its wire fields. */
    @JsonCreator
    public GetPageInput(
            @JsonProperty("pageId") String pageId,
            @JsonProperty("bodyRepresentation") String bodyRepresentation,
            @JsonProperty("bodyFormat") String bodyFormat,
            @JsonProperty("maxBodyCharacters") int maxBodyCharacters) {
        this.pageId = pageId == null ? "" : pageId;
        this.bodyRepresentation = bodyRepresentation == null ? "" : bodyRepresentation;
        this.bodyFormat = bodyFormat == null ? "" : bodyFormat;
        this.maxBodyCharacters = maxBodyCharacters;
    }
}
