// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** PullRequestFilePage is one bounded page of changed files. NextPage is zero when no page follows. */
public final class PullRequestFilePage {
    /** Files holds this page's changed files in GitHub's order. */
    public final List<PullRequestFile> files;
    /** `next_page` is the one-based page that follows, or zero when this is the last page. */
    public final long nextPage;

    /** Construct the typed value. */
    @JsonCreator
    public PullRequestFilePage(
            @JsonProperty("files") List<PullRequestFile> files,
            @JsonProperty("nextPage") long nextPage) {
        this.files = files == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(files));
        this.nextPage = nextPage;
    }
}
