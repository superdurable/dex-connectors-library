// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.baishancloud;

import com.fasterxml.jackson.annotation.*;

/** CDN domain to look up. */
public final class DescribeDomainInput {
    /** CDN domain name. */
    public final String domain;

    /** Restore the domain fields from Dex. */
    @JsonCreator
    public DescribeDomainInput(@JsonProperty("domain") String domain) {
        this.domain = domain;
    }
}
