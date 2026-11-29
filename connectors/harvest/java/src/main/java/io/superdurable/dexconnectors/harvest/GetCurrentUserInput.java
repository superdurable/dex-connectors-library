// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** GetCurrentUserInput selects the user who owns the connection. */
@JsonAutoDetect(fieldVisibility = JsonAutoDetect.Visibility.ANY)
public final class GetCurrentUserInput {
    /** Construct the Harvest GetCurrentUserInput value. */
    @JsonCreator
    public GetCurrentUserInput() {}
}
