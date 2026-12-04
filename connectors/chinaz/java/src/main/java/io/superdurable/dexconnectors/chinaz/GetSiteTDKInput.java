// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chinaz;

import com.fasterxml.jackson.annotation.*;

/** Public domain to look up. */
public final class GetSiteTDKInput {
    /** Lowercase hostname without a scheme, port, or path. */
    public final String domain;

    /** Construct the request. */
    @JsonCreator
    public GetSiteTDKInput(@JsonProperty("domain") String domain) {
        this.domain = domain == null ? "" : domain;
    }
}
