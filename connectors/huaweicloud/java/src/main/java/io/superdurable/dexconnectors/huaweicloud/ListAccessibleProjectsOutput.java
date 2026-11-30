// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.huaweicloud;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Projects accessible to the connected IAM user. */
public final class ListAccessibleProjectsOutput {
    /** Projects in the order returned by HuaweiCloud. */
    public final List<AccessibleProject> projects;

    /** Bind the project summaries returned by the query. */
    @JsonCreator
    public ListAccessibleProjectsOutput(
            @JsonProperty("projects") List<AccessibleProject> projects) {
        this.projects = Objects.requireNonNull(projects);
    }
}
