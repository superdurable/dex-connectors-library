// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListDeploysInput names the site whose deploys are listed. */
public final class ListDeploysInput {
    /** SiteID is the API site ID or accepted site domain. */
    @JsonProperty("siteId")
    public final String siteId;

    /** Construct the ListDeploysInput value. */
    @JsonCreator
    public ListDeploysInput(@JsonProperty("siteId") String siteId) {
        this.siteId = siteId == null ? "" : siteId;
    }
}
