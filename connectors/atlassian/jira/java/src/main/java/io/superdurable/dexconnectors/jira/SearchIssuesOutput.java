// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** One page of Jira issues and the continuation for these search criteria. */
public final class SearchIssuesOutput {
    /** The exact JQL sent to Jira. */
    public final String jql;
    /** The matching issues. Empty on a failed search. */
    public final List<Issue> issues;
    /** Opaque continuation. Empty when Jira returns no further page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextPageToken;

    /**
     * Create the wire-compatible SearchIssuesOutput value.
     *
     * @param jql The exact JQL sent to Jira.
     * @param issues The matching issues. Empty on a failed search.
     * @param nextPageToken Opaque continuation. Empty when Jira returns no further page.
     */
    @JsonCreator
    public SearchIssuesOutput(
            @JsonProperty("jql") String jql,
            @JsonProperty("issues") List<Issue> issues,
            @JsonProperty("nextPageToken") String nextPageToken) {
        this.jql = JiraIssueWire.optionalText(jql);
        this.issues = JiraIssueWire.immutableList(issues);
        this.nextPageToken = JiraIssueWire.optionalText(nextPageToken);
    }
}
