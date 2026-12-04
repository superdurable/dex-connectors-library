// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rongcloud;

import com.fasterxml.jackson.annotation.*;

/** Current IM presence reported by RongCloud. */
public final class CheckUserOnlineOutput {
    /** True if the user is online. */
    public final boolean isOnline;

    /** Restore the reported presence from Dex. */
    @JsonCreator
    public CheckUserOnlineOutput(@JsonProperty("isOnline") boolean isOnline) {
        this.isOnline = isOnline;
    }
}
