// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** IssuePage is one bounded page of issues. NextPage is zero when no page follows. */
public final class IssuePage {
    /** Issues holds this page's issues, newest created first. GitHub also lists pull requests, which are left out, so a page can hold fewer than {@code pageSize} issues while {@code nextPage} is nonzero. */
    public final List<Issue> issues;
    /** {@code nextPage} is the one-based page that follows, or zero when this is the last page. */
    public final long nextPage;

    /** Construct the typed value. */
    @JsonCreator
    public IssuePage(
            @JsonProperty("issues") List<Issue> issues,
            @JsonProperty("nextPage") long nextPage) {
        this.issues = issues == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(issues));
        this.nextPage = nextPage;
    }
}
