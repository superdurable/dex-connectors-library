// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chinaz;

import com.fasterxml.jackson.annotation.*;

/** Public metadata returned by the Chinaz index. */
public final class SiteTDK {
    /** Requested domain. */
    public final String domain;

    /** Indexed page title. */
    public final String title;

    /** Indexed keywords. */
    public final String keywords;

    /** Indexed site description. */
    public final String description;

    /** Site IP address reported by Chinaz. */
    public final String ipAddress;

    /** Construct the site metadata. */
    @JsonCreator
    public SiteTDK(
            @JsonProperty("domain") String domain,
            @JsonProperty("title") String title,
            @JsonProperty("keywords") String keywords,
            @JsonProperty("description") String description,
            @JsonProperty("ipAddress") String ipAddress) {
        this.domain = domain == null ? "" : domain;
        this.title = title == null ? "" : title;
        this.keywords = keywords == null ? "" : keywords;
        this.description = description == null ? "" : description;
        this.ipAddress = ipAddress == null ? "" : ipAddress;
    }
}
