// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

/** ReadPageMetadataInput selects the article page whose head metadata is read. */
public final class ReadPageMetadataInput {
    /**
     * URL is the absolute http or https URL of one HTML page, such as a post URL from readSitemap.
     * An http URL is requested over https at the same host.
     */
    public final String url;

    /** Construct the typed ReadPageMetadataInput value. */
    @JsonCreator
    public ReadPageMetadataInput(@JsonProperty("url") String url) {
        this.url = url == null ? "" : url;
    }

    static ReadPageMetadataInput empty() {
        return new ReadPageMetadataInput(null);
    }
}
