// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.annotation.*;

/** Snowflake's acknowledgment that it accepted a statement for asynchronous execution. */
public final class StatementSubmission {
    /** UUID-shaped handle used to read or cancel this statement. */
    public final String statementHandle;

    /** RFC 3339 creation time, omitted when Snowflake does not supply it. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final String submittedAt;

    /** Restore a submission from its durable wire value. */
    @JsonCreator
    public StatementSubmission(
            @JsonProperty("statementHandle") String handle,
            @JsonProperty("submittedAt") String submittedAt) {
        this.statementHandle = handle;
        this.submittedAt = submittedAt;
    }
}
