// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** The created issue identity or the requested project and title when creation is unconfirmed. */
public final class CreateIssueOutput {
    /** Jira numeric issue ID, empty for non-success branches. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String issueId;
    /** Current Jira issue key, empty for non-success branches. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String issueKey;
    /** Requested project key, when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String projectKey;
    /** Requested numeric project ID, when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String projectId;
    /** Requested issue title. */
    public final String summary;
    /** Sorted field IDs Jira identified when refusing the request. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> rejectedFieldIds;

    /**
     * Create the wire-compatible CreateIssueOutput value.
     *
     * @param issueId Jira numeric issue ID, empty for non-success branches.
     * @param issueKey Current Jira issue key, empty for non-success branches.
     * @param projectKey Requested project key, when supplied.
     * @param projectId Requested numeric project ID, when supplied.
     * @param summary Requested issue title.
     * @param rejectedFieldIds Sorted field IDs Jira identified when refusing the request.
     */
    @JsonCreator
    public CreateIssueOutput(
            @JsonProperty("issueId") String issueId,
            @JsonProperty("issueKey") String issueKey,
            @JsonProperty("projectKey") String projectKey,
            @JsonProperty("projectId") String projectId,
            @JsonProperty("summary") String summary,
            @JsonProperty("rejectedFieldIds") List<String> rejectedFieldIds) {
        this.issueId = JiraIssueWire.optionalText(issueId);
        this.issueKey = JiraIssueWire.optionalText(issueKey);
        this.projectKey = JiraIssueWire.optionalText(projectKey);
        this.projectId = JiraIssueWire.optionalText(projectId);
        this.summary = JiraIssueWire.optionalText(summary);
        this.rejectedFieldIds = JiraIssueWire.immutableList(rejectedFieldIds);
    }
}
