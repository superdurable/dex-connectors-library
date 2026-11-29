// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rongcloud;

import com.fasterxml.jackson.annotation.*;

/** Existing IM user to inspect. */
public final class CheckUserOnlineInput {
    /** RongCloud IM user identifier. */
    public final String userId;

    /** Restore the IM user identifier from Dex. */
    @JsonCreator
    public CheckUserOnlineInput(@JsonProperty("userId") String userId) {
        this.userId = userId;
    }
}
