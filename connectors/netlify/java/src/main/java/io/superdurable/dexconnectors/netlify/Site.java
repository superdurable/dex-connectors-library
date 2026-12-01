// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Site is a Netlify site summary. */
public final class Site {
    /** ID is the API site identifier, shown as Project ID in Netlify. */
    @JsonProperty("id")
    public final String id;

    /** Name is the site name. */
    @JsonProperty("name")
    public final String name;

    /** URL is the site's public URL. */
    @JsonProperty("url")
    public final String url;

    /** AdminURL links to the Netlify management page. */
    @JsonProperty("admin_url")
    public final String adminUrl;

    /** Construct the Site value. */
    @JsonCreator
    public Site(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("url") String url,
            @JsonProperty("admin_url") String adminUrl) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.url = url == null ? "" : url;
        this.adminUrl = adminUrl == null ? "" : adminUrl;
    }
}
