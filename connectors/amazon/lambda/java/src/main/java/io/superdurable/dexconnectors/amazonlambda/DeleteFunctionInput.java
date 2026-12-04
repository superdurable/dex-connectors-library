// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** DeleteFunctionInput identifies a complete function to delete. */
public final class DeleteFunctionInput {
    /** FunctionName identifies the complete function and all its versions and aliases. */
    public final String functionName;

    /** Construct the durable DeleteFunctionInput value. */
    @JsonCreator
    public DeleteFunctionInput(@JsonProperty("functionName") String functionName) {
        this.functionName = functionName == null ? "" : functionName;
    }
}
