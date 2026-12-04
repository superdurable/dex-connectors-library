// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Add one plain-text comment to a Jira issue. */
public final class AddCommentInput {
    /** Numeric issue ID or current Jira issue key. */
    public final String issueIdOrKey;
    /** Plain text of up to 32767 characters. Blank lines separate paragraphs. */
    public final String body;

    /**
     * Create the wire-compatible AddCommentInput value.
     *
     * @param issueIdOrKey Numeric issue ID or current Jira issue key.
     * @param body Plain text of up to 32767 characters. Blank lines separate paragraphs.
     */
    @JsonCreator
    public AddCommentInput(
            @JsonProperty("issueIdOrKey") String issueIdOrKey,
            @JsonProperty("body") String body) {
        this.issueIdOrKey = JiraIssueWire.optionalText(issueIdOrKey);
        this.body = JiraIssueWire.optionalText(body);
    }
}
