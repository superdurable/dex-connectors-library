// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** One page's current version as observed by the Confluence pageChanged Trigger. */
public final class PageChangedEvent {
    /** Atlassian Cloud site ID of the page. */
    public final String cloudId;
    /** created for the first published version or updated for later versions. */
    public final String changeKind;
    /** Delivered page metadata and version. Use getPage to read its body. */
    public final PageSummary page;

    /** Restore a delivered event from its wire fields. */
    @JsonCreator
    public PageChangedEvent(@JsonProperty("cloudId") String cloudId,
            @JsonProperty("changeKind") String changeKind, @JsonProperty("page") PageSummary page) {
        this.cloudId = cloudId;
        this.changeKind = changeKind;
        this.page = page;
    }
}
