// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Resolved data source and any created page that Notion has identified. */
public final class CreatePageOutput {
    /** Data source ID when resolved. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String dataSourceId;
    /** Page ID when returned or confirmed by Notion. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String pageId;
    /** Page returned or confirmed by Notion. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final NotionPage page;
    /** Whether Notion returned the saved page ID in this attempt's HTTP 503 response. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean confirmedAfterTimeout;

    /** Restore the created page and confirmation state. */
    @JsonCreator
    public CreatePageOutput(@JsonProperty("dataSourceId") String dataSourceId, @JsonProperty("pageId") String pageId,
            @JsonProperty("page") NotionPage page, @JsonProperty("confirmedAfterTimeout") boolean confirmedAfterTimeout) {
        this.dataSourceId = NotionRecords.empty(dataSourceId);
        this.pageId = NotionRecords.empty(pageId);
        this.page = page;
        this.confirmedAfterTimeout = confirmedAfterTimeout;
    }
}
