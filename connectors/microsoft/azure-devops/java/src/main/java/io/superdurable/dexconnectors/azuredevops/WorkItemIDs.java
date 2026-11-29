// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import com.fasterxml.jackson.annotation.*;

/** Provider result for Azure DevOps. */
public final class WorkItemIDs {
    /** Matching work item IDs in provider order. */
    public final java.util.List<Long> ids;

    /** Construct the typed fields used by Dex. */
    @JsonCreator
    public WorkItemIDs(@JsonProperty("ids") java.util.List<Long> ids) {
        this.ids = ids;
    }
}
