// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.easemob;

import com.fasterxml.jackson.annotation.*;

/** GetUserDetailInput selects one IM user by ID. */
public final class GetUserDetailInput {
    /**
     * UserID is the registered IM user ID, with lowercase letters, digits, underscore, hyphen, or
     * period.
     */
    public final String userId;

    /** Construct the typed GetUserDetailInput value. */
    @JsonCreator
    public GetUserDetailInput(@JsonProperty("userId") String userId) {
        this.userId = userId == null ? "" : userId;
    }
}
