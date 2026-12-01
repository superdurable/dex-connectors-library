// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** FunctionDetails returns the stable identity of a Lambda function. */
public final class FunctionDetails {
    /** Function name. */
    public final String name;

    /** Function ARN. */
    public final String arn;

    /** Construct the durable FunctionDetails value. */
    @JsonCreator
    public FunctionDetails(@JsonProperty("name") String name, @JsonProperty("arn") String arn) {
        this.name = name == null ? "" : name;
        this.arn = arn == null ? "" : arn;
    }
}
