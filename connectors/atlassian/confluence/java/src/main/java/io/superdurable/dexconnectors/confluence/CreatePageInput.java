// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Publish a page. Supply exactly one space ID or space key. */
public final class CreatePageInput {
    /** Numeric destination space ID. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String spaceId;
    /** Confluence space key. The connector resolves its numeric ID. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String spaceKey;
    /** Numeric parent page ID. Blank uses the space homepage. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String parentPageId;
    /** Single-line title, up to 255 characters, unique within the space. */
    public final String title;
    /** Page body, up to 262144 characters. */
    public final String body;
    /** markdown or plainText. Blank uses Markdown. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String bodyFormat;

    /** Construct this value from its wire fields. */
    @JsonCreator
    public CreatePageInput(
            @JsonProperty("spaceId") String spaceId,
            @JsonProperty("spaceKey") String spaceKey,
            @JsonProperty("parentPageId") String parentPageId,
            @JsonProperty("title") String title,
            @JsonProperty("body") String body,
            @JsonProperty("bodyFormat") String bodyFormat) {
        this.spaceId = spaceId == null ? "" : spaceId;
        this.spaceKey = spaceKey == null ? "" : spaceKey;
        this.parentPageId = parentPageId == null ? "" : parentPageId;
        this.title = title == null ? "" : title;
        this.body = body == null ? "" : body;
        this.bodyFormat = bodyFormat == null ? "" : bodyFormat;
    }
}
