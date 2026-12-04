// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** The workflow status before and after an attempt to move the issue. */
public final class TransitionIssueOutput {
    /** Stable numeric issue ID. */
    public final String issueId;
    /** Current Jira issue key. */
    public final String issueKey;
    /** Status read before this attempt acted. */
    public final Issue.Status previousStatus;
    /** Resulting status. */
    public final Issue.Status status;
    /** The matched transition when known. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final TransitionReference transition;
    /** Whether this attempt found the issue already in its destination. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isAlreadyInDestinationStatus;
    /** Up to 50 available transitions when the requested one could not be applied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<TransitionReference> availableTransitions;
    /** Sorted field IDs Jira identified when refusing the transition. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> rejectedFieldIds;

    /**
     * Create the wire-compatible TransitionIssueOutput value.
     *
     * @param issueId Stable numeric issue ID.
     * @param issueKey Current Jira issue key.
     * @param previousStatus Status read before this attempt acted.
     * @param status Resulting status.
     * @param transition The matched transition when known.
     * @param isAlreadyInDestinationStatus Whether this attempt found the issue already in its destination.
     * @param availableTransitions Up to 50 available transitions when the requested one could not be applied.
     * @param rejectedFieldIds Sorted field IDs Jira identified when refusing the transition.
     */
    @JsonCreator
    public TransitionIssueOutput(
            @JsonProperty("issueId") String issueId,
            @JsonProperty("issueKey") String issueKey,
            @JsonProperty("previousStatus") Issue.Status previousStatus,
            @JsonProperty("status") Issue.Status status,
            @JsonProperty("transition") TransitionReference transition,
            @JsonProperty("isAlreadyInDestinationStatus") boolean isAlreadyInDestinationStatus,
            @JsonProperty("availableTransitions") List<TransitionReference> availableTransitions,
            @JsonProperty("rejectedFieldIds") List<String> rejectedFieldIds) {
        this.issueId = JiraIssueWire.optionalText(issueId);
        this.issueKey = JiraIssueWire.optionalText(issueKey);
        this.previousStatus = previousStatus == null ? new Issue.Status("", "", "") : previousStatus;
        this.status = status == null ? new Issue.Status("", "", "") : status;
        this.transition = transition;
        this.isAlreadyInDestinationStatus = isAlreadyInDestinationStatus;
        this.availableTransitions = JiraIssueWire.immutableList(availableTransitions);
        this.rejectedFieldIds = JiraIssueWire.immutableList(rejectedFieldIds);
    }
}
