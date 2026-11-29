// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import com.fasterxml.jackson.annotation.*;

/** Provider result for Azure DevOps. */
public final class WorkItemMetadata {
    /** Work item identifier. */
    public final long id;

    /** Work item title. */
    public final String title;

    /** Workflow state. */
    public final String state;

    /** Work item type. */
    public final String workItemType;

    /** Construct the typed fields used by Dex. */
    @JsonCreator
    public WorkItemMetadata(
            @JsonProperty("id") long id,
            @JsonProperty("title") String title,
            @JsonProperty("state") String state,
            @JsonProperty("workItemType") String workItemType) {
        this.id = id;
        this.title = title;
        this.state = state;
        this.workItemType = workItemType;
    }
}
