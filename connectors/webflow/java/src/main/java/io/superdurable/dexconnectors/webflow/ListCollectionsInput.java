// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import com.fasterxml.jackson.annotation.*;

/** Request for listCollections. */
public final class ListCollectionsInput {
    /** 24-character hexadecimal Webflow site ID. */
    public final String siteId;

    /** Select the CMS resource and page for this request. */
    @JsonCreator
    public ListCollectionsInput(@JsonProperty("siteId") String siteId) {
        this.siteId = siteId;
    }
}
