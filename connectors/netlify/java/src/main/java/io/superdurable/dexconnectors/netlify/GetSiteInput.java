// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** GetSiteInput identifies one Netlify site by Project ID or accepted domain. */
public final class GetSiteInput {
    /** SiteID is the Project ID or accepted site domain. */
    @JsonProperty("siteId")
    public final String siteId;

    /** Construct the GetSiteInput value. */
    @JsonCreator
    public GetSiteInput(@JsonProperty("siteId") String siteId) {
        this.siteId = siteId == null ? "" : siteId;
    }
}
