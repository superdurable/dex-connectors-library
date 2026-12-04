// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.suxin;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Organizations accessible to the application's default user. */
public final class ListOrganizationsOutput {
    /** Organizations in the order returned by Suxin. */
    public final List<OrganizationSummary> organizations;

    /** Bind the organization summaries returned by the query. */
    @JsonCreator
    public ListOrganizationsOutput(
            @JsonProperty("organizations") List<OrganizationSummary> organizations) {
        this.organizations = Objects.requireNonNull(organizations);
    }
}
