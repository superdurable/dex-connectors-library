// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import com.fasterxml.jackson.annotation.*;

/** Provider result for Azure DevOps. */
public final class ProjectMetadata {
    /** Project identifier. */
    public final String id;

    /** Project name. */
    public final String name;

    /** Project state. */
    public final String state;

    /** Construct the typed fields used by Dex. */
    @JsonCreator
    public ProjectMetadata(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("state") String state) {
        this.id = id;
        this.name = name;
        this.state = state;
    }
}
