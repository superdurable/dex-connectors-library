// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import com.fasterxml.jackson.annotation.*;

/** Provider result for Azure DevOps. */
public final class Projects {
    /** Projects in provider order. */
    public final java.util.List<ProjectMetadata> projects;

    /** Requested page size. */
    public final long top;

    /** Requested offset. */
    public final long skip;

    /** Construct the typed fields used by Dex. */
    @JsonCreator
    public Projects(
            @JsonProperty("projects") java.util.List<ProjectMetadata> projects,
            @JsonProperty("top") long top,
            @JsonProperty("skip") long skip) {
        this.projects = projects;
        this.top = top;
        this.skip = skip;
    }
}
