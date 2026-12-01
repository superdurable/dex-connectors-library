// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** FunctionWriteResult confirms the function is absent after a deletion. */
public final class FunctionWriteResult {
    /** Applied confirms the function is absent. */
    public final boolean applied;

    /** Construct the durable FunctionWriteResult value. */
    @JsonCreator
    public FunctionWriteResult(@JsonProperty("applied") boolean applied) {
        this.applied = applied;
    }
}
