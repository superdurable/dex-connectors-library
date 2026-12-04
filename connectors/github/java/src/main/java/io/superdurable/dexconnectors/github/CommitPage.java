// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** CommitPage is one bounded page of commits. NextPage is zero when no page follows. */
public final class CommitPage {
    /** Commits holds this page's commits in GitHub's order, newest first. */
    public final List<CommitSummary> commits;
    /** {@code nextPage} is the one-based page that follows, or zero when this is the last page. */
    public final long nextPage;

    /** Construct the typed value. */
    @JsonCreator
    public CommitPage(
            @JsonProperty("commits") List<CommitSummary> commits,
            @JsonProperty("nextPage") long nextPage) {
        this.commits = commits == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(commits));
        this.nextPage = nextPage;
    }
}
