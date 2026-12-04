// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

/** DiscoverFeedsInput selects the HTML page whose advertised feeds are listed. */
public final class DiscoverFeedsInput {
    /**
     * URL is the absolute http or https URL of an HTML page, usually a site's home page or blog
     * index, such as https://go.dev/blog/. An http URL is requested over https at the same host.
     */
    public final String url;

    /** Construct the typed DiscoverFeedsInput value. */
    @JsonCreator
    public DiscoverFeedsInput(@JsonProperty("url") String url) {
        this.url = url == null ? "" : url;
    }

    static DiscoverFeedsInput empty() {
        return new DiscoverFeedsInput(null);
    }
}
