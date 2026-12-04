// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** GetFunctionInput identifies one Lambda function in the configured Region. */
public final class GetFunctionInput {
    /** Function functionName. */
    public final String functionName;

    /** Construct the durable GetFunctionInput value. */
    @JsonCreator
    public GetFunctionInput(@JsonProperty("functionName") String functionName) {
        this.functionName = functionName == null ? "" : functionName;
    }
}
