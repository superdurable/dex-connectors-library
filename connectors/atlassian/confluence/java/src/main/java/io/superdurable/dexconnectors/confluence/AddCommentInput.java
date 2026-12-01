// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Add a footer comment to one Confluence page. */
public final class AddCommentInput {
    /** Numeric page ID. */
    public final String pageId;
    /** Comment body, up to 262144 characters. */
    public final String body;
    /** markdown or plainText. Blank uses Markdown. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String bodyFormat;

    /** Construct a comment request from its wire fields. */
    @JsonCreator public AddCommentInput(@JsonProperty("pageId") String pageId,
            @JsonProperty("body") String body, @JsonProperty("bodyFormat") String bodyFormat) {
        this.pageId = pageId == null ? "" : pageId;
        this.body = body == null ? "" : body;
        this.bodyFormat = bodyFormat == null ? "" : bodyFormat;
    }
}
