// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xtwitter;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Selection for a public profile lookup. */
public final class GetUserInput {
    /** Public handle without @. */
    public final String username;

    /** Construct the selection for a public profile lookup. */
    @JsonCreator
    public GetUserInput(@JsonProperty("username") String username) {
        this.username = username == null ? "" : username;
    }
}
