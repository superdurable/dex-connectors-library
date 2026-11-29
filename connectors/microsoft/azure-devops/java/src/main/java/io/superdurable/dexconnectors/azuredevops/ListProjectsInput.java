// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import com.fasterxml.jackson.annotation.*;

/** Query input for Azure DevOps. */
public final class ListProjectsInput {
    /** Maximum number of projects, from 1 to 100. */
    public final long top;

    /** Nonnegative page offset. Defaults to zero. */
    public final long skip;

    /** Construct the typed fields used by Dex. */
    @JsonCreator
    public ListProjectsInput(@JsonProperty("top") long top, @JsonProperty("skip") long skip) {
        this.top = top;
        this.skip = skip;
    }
}
