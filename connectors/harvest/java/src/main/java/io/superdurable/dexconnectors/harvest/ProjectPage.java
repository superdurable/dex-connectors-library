// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ProjectPage contains projects and a cursor for the next page. */
public final class ProjectPage {
    /** Projects contains the returned Harvest projects. */
    public final List<Project> projects;

    /** NextCursor selects the next page; blank means this was the last page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextCursor;

    /** Construct the Harvest ProjectPage value. */
    @JsonCreator
    public ProjectPage(
            @JsonProperty("projects") List<Project> projects,
            @JsonProperty("nextCursor") String nextCursor) {
        this.projects = projects == null ? Collections.emptyList() : projects;
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
