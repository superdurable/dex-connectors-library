// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** CancelStatementInput identifies the statement to cancel. */
public final class CancelStatementInput {
    /** StatementHandle is the UUID-shaped statement handle returned by submitStatement. */
    @JsonProperty("statementHandle")
    public final String statementHandle;

    /** Construct the CancelStatementInput value. */
    @JsonCreator
    public CancelStatementInput(@JsonProperty("statementHandle") String statementHandle) {
        this.statementHandle = statementHandle == null ? "" : statementHandle;
    }
}
