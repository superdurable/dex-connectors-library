// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bocha;

import com.fasterxml.jackson.annotation.*;

/** Metadata for one matching page. */
public final class WebResult {
    /** Title of the matching page. */
    public final String title;

    /** HTTPS address of the public page. */
    public final String url;

    /** Short excerpt supplied by the provider. */
    public final String snippet;

    /** Construct the value used by Dex. */
    @JsonCreator
    public WebResult(
            @JsonProperty("title") String title,
            @JsonProperty("url") String url,
            @JsonProperty("snippet") String snippet) {
        this.title = title;
        this.url = url;
        this.snippet = snippet;
    }
}
