// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** One Jira issue version observed by the issueChanged polling Trigger. */
public final class IssueChangedEvent {
    /** The Atlassian Cloud site containing the issue. */
    public final String cloudId;
    /** The created or updated change kind inferred from the issue timestamps. */
    public final String changeKind;
    /** Standard search fields for this issue version. */
    public final Issue issue;

    /**
     * Decode a delivered issue-change payload.
     *
     * @param cloudId Jira site UUID
     * @param changeKind created or updated
     * @param issue the observed issue version
     */
    @JsonCreator
    public IssueChangedEvent(@JsonProperty("cloudId") String cloudId,
            @JsonProperty("changeKind") String changeKind, @JsonProperty("issue") Issue issue) {
        this.cloudId = cloudId;
        this.changeKind = changeKind;
        this.issue = issue;
    }
}
