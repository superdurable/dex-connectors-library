// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** StatementCancellation identifies the statement whose cancellation Snowflake accepted. */
public final class StatementCancellation {
    /** StatementHandle is the UUID-shaped statement handle. */
    @JsonProperty("statementHandle")
    public final String statementHandle;

    /** Construct the StatementCancellation value. */
    @JsonCreator
    public StatementCancellation(@JsonProperty("statementHandle") String statementHandle) {
        this.statementHandle = statementHandle == null ? "" : statementHandle;
    }
}
