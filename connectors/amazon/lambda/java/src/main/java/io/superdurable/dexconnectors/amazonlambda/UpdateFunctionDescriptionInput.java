// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** UpdateFunctionDescriptionInput sets the complete description of one function. */
public final class UpdateFunctionDescriptionInput {
    /** FunctionName identifies the unpublished function configuration. */
    public final String functionName;

    /** Description replaces the entire description; blank clears it. */
    public final String description;

    /** Construct the durable UpdateFunctionDescriptionInput value. */
    @JsonCreator
    public UpdateFunctionDescriptionInput(
            @JsonProperty("functionName") String functionName,
            @JsonProperty("description") String description) {
        this.functionName = functionName == null ? "" : functionName;
        this.description = description == null ? "" : description;
    }
}
