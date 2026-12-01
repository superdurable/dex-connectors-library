// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** DeleteSiteInput identifies the site to delete. */
public final class DeleteSiteInput {
    /** SiteID is the Netlify Project ID. */
    @JsonProperty("siteId")
    public final String siteId;

    /** Construct the DeleteSiteInput value. */
    @JsonCreator
    public DeleteSiteInput(@JsonProperty("siteId") String siteId) {
        this.siteId = siteId == null ? "" : siteId;
    }
}
