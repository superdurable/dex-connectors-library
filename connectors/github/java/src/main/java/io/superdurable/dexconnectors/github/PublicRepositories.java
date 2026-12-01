// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** A bounded collection of public repositories owned by one GitHub account. */
public final class PublicRepositories {
    /** Repositories ordered by most recent push, then ascending ID. */
    public final List<Repository> repositories;
    /** Whether the result limit may have excluded additional repositories. */
    public final boolean truncated;

    /** Construct the typed value. */
    @JsonCreator
    public PublicRepositories(
            @JsonProperty("repositories") List<Repository> repositories,
            @JsonProperty("truncated") boolean truncated) {
        this.repositories = repositories == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(repositories));
        this.truncated = truncated;
    }
}
