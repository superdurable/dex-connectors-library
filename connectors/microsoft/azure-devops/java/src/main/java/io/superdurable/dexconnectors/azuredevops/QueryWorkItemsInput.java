// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import com.fasterxml.jackson.annotation.*;

/** Query input for Azure DevOps. */
public final class QueryWorkItemsInput {
    /** Project name or ID. */
    public final String project;

    /** Read-only WIQL SELECT query. */
    public final String wiql;

    /** Maximum number of results, from 1 to 200. */
    public final long top;

    /** Construct the typed fields used by Dex. */
    @JsonCreator
    public QueryWorkItemsInput(
            @JsonProperty("project") String project,
            @JsonProperty("wiql") String wiql,
            @JsonProperty("top") long top) {
        this.project = project;
        this.wiql = wiql;
        this.top = top;
    }
}
