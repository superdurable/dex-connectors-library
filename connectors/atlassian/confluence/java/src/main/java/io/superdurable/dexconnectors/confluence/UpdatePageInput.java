// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Replace the title and complete body at the next page version. */
public final class UpdatePageInput {
    /** Numeric Confluence page ID. */
    public final String pageId;
    /** Single-line page title, up to 255 characters. Repeat it to keep the same title. */
    public final String title;
    /** Complete new page body, up to 262144 characters. */
    public final String body;
    /** markdown or plainText. Blank uses Markdown. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String bodyFormat;
    /** Current version plus one. Confluence accepts a version number once. */
    public final long nextVersionNumber;
    /** Optional single-line change summary, up to 200 characters. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String versionMessage;

    /** Construct this value from its wire fields. */
    @JsonCreator
    public UpdatePageInput(
            @JsonProperty("pageId") String pageId,
            @JsonProperty("title") String title,
            @JsonProperty("body") String body,
            @JsonProperty("bodyFormat") String bodyFormat,
            @JsonProperty("nextVersionNumber") long nextVersionNumber,
            @JsonProperty("versionMessage") String versionMessage) {
        this.pageId = pageId == null ? "" : pageId;
        this.title = title == null ? "" : title;
        this.body = body == null ? "" : body;
        this.bodyFormat = bodyFormat == null ? "" : bodyFormat;
        this.nextVersionNumber = nextVersionNumber;
        this.versionMessage = versionMessage == null ? "" : versionMessage;
    }
}
