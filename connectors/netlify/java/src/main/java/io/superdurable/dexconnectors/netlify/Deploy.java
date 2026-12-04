// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Deploy is a Netlify deploy summary. */
public final class Deploy {
    /** ID is the deployment identifier. */
    @JsonProperty("id")
    public final String id;

    /** SiteID identifies its Netlify site. */
    @JsonProperty("site_id")
    public final String siteId;

    /** State is the provider-reported deployment state. */
    @JsonProperty("state")
    public final String state;

    /** URL is the deployment URL. */
    @JsonProperty("url")
    public final String url;

    /** Construct the Deploy value. */
    @JsonCreator
    public Deploy(
            @JsonProperty("id") String id,
            @JsonProperty("site_id") String siteId,
            @JsonProperty("state") String state,
            @JsonProperty("url") String url) {
        this.id = id == null ? "" : id;
        this.siteId = siteId == null ? "" : siteId;
        this.state = state == null ? "" : state;
        this.url = url == null ? "" : url;
    }
}
