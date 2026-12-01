// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select a Jira workflow transition. Every supplied selector must match the same transition. */
public final class TransitionIssueInput {
    /** Issue key such as OPS-43 or numeric issue ID. */
    public final String issueIdOrKey;
    /** Numeric workflow transition ID. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String transitionId;
    /** Transition name as Jira shows it on the issue, compared without case. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String transitionName;
    /** Name of the desired status. If already there, this attempt sends nothing. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String destinationStatusName;
    /** Optional resolution to set when the transition screen accepts one. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String resolutionName;

    /**
     * Create the wire-compatible TransitionIssueInput value.
     *
     * @param issueIdOrKey Issue key such as OPS-43 or numeric issue ID.
     * @param transitionId Numeric workflow transition ID.
     * @param transitionName Transition name as Jira shows it on the issue, compared without case.
     * @param destinationStatusName Name of the desired status. If already there, this attempt sends nothing.
     * @param resolutionName Optional resolution to set when the transition screen accepts one.
     */
    @JsonCreator
    public TransitionIssueInput(
            @JsonProperty("issueIdOrKey") String issueIdOrKey,
            @JsonProperty("transitionId") String transitionId,
            @JsonProperty("transitionName") String transitionName,
            @JsonProperty("destinationStatusName") String destinationStatusName,
            @JsonProperty("resolutionName") String resolutionName) {
        this.issueIdOrKey = JiraIssueWire.optionalText(issueIdOrKey);
        this.transitionId = JiraIssueWire.optionalText(transitionId);
        this.transitionName = JiraIssueWire.optionalText(transitionName);
        this.destinationStatusName = JiraIssueWire.optionalText(destinationStatusName);
        this.resolutionName = JiraIssueWire.optionalText(resolutionName);
    }
}
