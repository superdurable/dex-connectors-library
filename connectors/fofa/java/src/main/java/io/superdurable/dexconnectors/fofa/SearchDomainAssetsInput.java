// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fofa;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Search one exact lowercase ASCII DNS domain. */
public final class SearchDomainAssetsInput {
    /** DNS domain without a URL scheme or wildcard. */
    public final String domain;

    /**
     * Create the SearchDomainAssetsInput value.
     *
     * @param domain DNS domain without a URL scheme or wildcard.
     */
    @JsonCreator
    public SearchDomainAssetsInput(
            @JsonProperty("domain") String domain) {
        this.domain = domain == null ? "" : domain;
    }
}
