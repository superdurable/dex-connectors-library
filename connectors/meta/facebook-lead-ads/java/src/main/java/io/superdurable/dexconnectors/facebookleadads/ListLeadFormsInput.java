// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

import com.fasterxml.jackson.annotation.*;

/** ListLeadFormsInput selects a Facebook Page and an optional pagination cursor. */
public final class ListLeadFormsInput {
    /** PageID is the numeric Page ID from Meta Business Suite. */
    @JsonProperty("pageId")
    public final String pageId;

    /** After is Meta's opaque cursor from a prior page; blank starts at the first page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    @JsonProperty("after")
    public final String after;

    /** Construct ListLeadFormsInput from its wire fields. */
    @JsonCreator
    public ListLeadFormsInput(
            @JsonProperty("pageId") String pageId, @JsonProperty("after") String after) {
        this.pageId = pageId == null ? "" : pageId;
        this.after = after == null ? "" : after;
    }
}
