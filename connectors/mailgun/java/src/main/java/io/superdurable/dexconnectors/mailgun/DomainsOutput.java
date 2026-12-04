// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** A page of account sending domains. */
public final class DomainsOutput {
    /** Returned domains in provider order. */
    public final List<Domain> domains;

    /** Provider-reported count across pages. */
    public final long totalCount;

    /** Construct the DomainsOutput value. */
    @JsonCreator
    public DomainsOutput(
            @JsonProperty("domains") List<Domain> domains,
            @JsonProperty("totalCount") long totalCount) {
        this.domains = domains;
        this.totalCount = totalCount;
    }
}
