// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** CancelDeployInput identifies the deploy to cancel. */
public final class CancelDeployInput {
    /** DeployID is the deploy identifier from a deploy listing. */
    @JsonProperty("deployId")
    public final String deployId;

    /** Construct the CancelDeployInput value. */
    @JsonCreator
    public CancelDeployInput(@JsonProperty("deployId") String deployId) {
        this.deployId = deployId == null ? "" : deployId;
    }
}
