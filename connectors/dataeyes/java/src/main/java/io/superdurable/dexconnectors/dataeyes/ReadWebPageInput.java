// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dataeyes;

import com.fasterxml.jackson.annotation.*;

/** Input to the readWebPage query. */
public final class ReadWebPageInput {
    /** Public HTTPS page URL without user information, query or fragment. */
    public final String url;

    /** Construct the ReadWebPageInput wire value. */
    @JsonCreator
    public ReadWebPageInput(@JsonProperty("url") String url) {
        this.url = url == null ? "" : url;
    }
}
