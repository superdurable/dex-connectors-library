// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** DeletedSite identifies the site removed by Netlify. */
public final class DeletedSite {
    /** SiteID is the Netlify Project ID. */
    @JsonProperty("siteId")
    public final String siteId;

    /** Construct the DeletedSite value. */
    @JsonCreator
    public DeletedSite(@JsonProperty("siteId") String siteId) {
        this.siteId = siteId == null ? "" : siteId;
    }
}
