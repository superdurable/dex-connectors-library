// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Reference for the created page or the existing page on titleConflict. */
public final class CreatePageOutput {
    /** Numeric page ID when a page was found. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String pageId;
    /** Requested page title. */
    public final String title;
    /** Numeric space ID, including a resolved key. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String spaceId;
    /** Requested space key when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String spaceKey;
    /** Numeric parent page ID, when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String parentPageId;
    /** Current page version, or zero if unavailable. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long versionNumber;
    /** HTTPS page URL when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String webUrl;
    /** Whether a title lookup confirmed this Step’s earlier write. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isConfirmedByTitleLookup;

    /** Construct this value from its wire fields. */
    @JsonCreator
    public CreatePageOutput(
            @JsonProperty("pageId") String pageId,
            @JsonProperty("title") String title,
            @JsonProperty("spaceId") String spaceId,
            @JsonProperty("spaceKey") String spaceKey,
            @JsonProperty("parentPageId") String parentPageId,
            @JsonProperty("versionNumber") long versionNumber,
            @JsonProperty("webUrl") String webUrl,
            @JsonProperty("isConfirmedByTitleLookup") boolean isConfirmedByTitleLookup) {
        this.pageId = pageId == null ? "" : pageId;
        this.title = title == null ? "" : title;
        this.spaceId = spaceId == null ? "" : spaceId;
        this.spaceKey = spaceKey == null ? "" : spaceKey;
        this.parentPageId = parentPageId == null ? "" : parentPageId;
        this.versionNumber = versionNumber;
        this.webUrl = webUrl == null ? "" : webUrl;
        this.isConfirmedByTitleLookup = isConfirmedByTitleLookup;
    }
}
