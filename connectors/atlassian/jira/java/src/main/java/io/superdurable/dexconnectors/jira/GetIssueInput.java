// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** Read one Jira issue by key or numeric ID. */
public final class GetIssueInput {
    /** Stable numeric ID or a key such as OPS-43. */
    public final String issueIdOrKey;
    /** Up to 20 additional Jira field IDs. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> additionalFields;

    /**
     * Create the wire-compatible GetIssueInput value.
     *
     * @param issueIdOrKey Stable numeric ID or a key such as OPS-43.
     * @param additionalFields Up to 20 additional Jira field IDs.
     */
    @JsonCreator
    public GetIssueInput(
            @JsonProperty("issueIdOrKey") String issueIdOrKey,
            @JsonProperty("additionalFields") List<String> additionalFields) {
        this.issueIdOrKey = JiraIssueWire.optionalText(issueIdOrKey);
        this.additionalFields = JiraIssueWire.immutableList(additionalFields);
    }
}
