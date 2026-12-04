// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Identifies the saved version or the current version on a conflict. */
public final class UpdatePageOutput {
    /** Requested page ID. */
    public final String pageId;
    /** Requested page title. */
    public final String title;
    /** Saved version, or the current version when another update conflicts. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long versionNumber;
    /** HTTPS page URL when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String webUrl;
    /** Whether reading the page or version history confirmed this Step’s edit. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isConfirmedByReadBack;

    /** Construct this value from its wire fields. */
    @JsonCreator
    public UpdatePageOutput(
            @JsonProperty("pageId") String pageId,
            @JsonProperty("title") String title,
            @JsonProperty("versionNumber") long versionNumber,
            @JsonProperty("webUrl") String webUrl,
            @JsonProperty("isConfirmedByReadBack") boolean isConfirmedByReadBack) {
        this.pageId = pageId == null ? "" : pageId;
        this.title = title == null ? "" : title;
        this.versionNumber = versionNumber;
        this.webUrl = webUrl == null ? "" : webUrl;
        this.isConfirmedByReadBack = isConfirmedByReadBack;
    }
}
