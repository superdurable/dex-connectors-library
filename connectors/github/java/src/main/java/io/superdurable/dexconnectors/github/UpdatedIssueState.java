// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** The resulting issue state. Definite failures carry only the requested issue number. */
public final class UpdatedIssueState {
    /** Issue number within the repository. */
    public final long number;
    /** GitHub web URL when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String url;
    /** Open or closed as returned by GitHub. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String state;
    /** State reason when returned by GitHub. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String stateReason;
    /** Last update time in UTC on success. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp updatedAt;

    /** Construct the typed value. */
    @JsonCreator
    public UpdatedIssueState(
            @JsonProperty("number") long number,
            @JsonProperty("url") String url,
            @JsonProperty("state") String state,
            @JsonProperty("stateReason") String stateReason,
            @JsonProperty("updatedAt") Rfc3339NanoTimestamp updatedAt) {
        this.number = number;
        this.url = url == null ? "" : url;
        this.state = state == null ? "" : state;
        this.stateReason = stateReason == null ? "" : stateReason;
        this.updatedAt = updatedAt;
    }
}
