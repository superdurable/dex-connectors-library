// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import com.fasterxml.jackson.annotation.*;

/** Query input for Azure DevOps. */
public final class GetWorkItemInput {
    /** Decimal work item ID. */
    public final String workItemId;

    /** Construct the typed fields used by Dex. */
    @JsonCreator
    public GetWorkItemInput(@JsonProperty("workItemId") String workItemId) {
        this.workItemId = workItemId;
    }
}
