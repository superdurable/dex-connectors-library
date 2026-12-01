// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** One page of releases in provider order. */
public final class ReleasePage {
    /** Releases visible to the authorized account, including drafts and prereleases when returned. */
    public final List<Release> releases;
    /** Next page number or zero on the final page. */
    public final long nextPage;

    /** Construct the typed value. */
    @JsonCreator
    public ReleasePage(
            @JsonProperty("releases") List<Release> releases,
            @JsonProperty("nextPage") long nextPage) {
        this.releases = releases == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(releases));
        this.nextPage = nextPage;
    }
}
