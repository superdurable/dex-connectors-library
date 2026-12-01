// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** MergedPullRequestPage is one bounded GitHub search page. NextPage is zero when no page follows. */
public final class MergedPullRequestPage {
    /** PullRequests holds this page's merged pull requests, newest created first. */
    public final List<MergedPullRequest> pullRequests;
    /** TotalCount is GitHub's count of every matching pull request. It can exceed the 1000 results that GitHub search serves. Narrow the window to read them all. */
    public final long totalCount;
    /** IncompleteResults reports that GitHub search timed out before it found every match. */
    public final boolean incompleteResults;
    /** {@code nextPage} is the one-based page that follows, or zero when this is the last page. */
    public final long nextPage;

    /** Construct the typed value. */
    @JsonCreator
    public MergedPullRequestPage(
            @JsonProperty("pullRequests") List<MergedPullRequest> pullRequests,
            @JsonProperty("totalCount") long totalCount,
            @JsonProperty("incompleteResults") boolean incompleteResults,
            @JsonProperty("nextPage") long nextPage) {
        this.pullRequests = pullRequests == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(pullRequests));
        this.totalCount = totalCount;
        this.incompleteResults = incompleteResults;
        this.nextPage = nextPage;
    }
}
