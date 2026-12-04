// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xingyapi;

import com.fasterxml.jackson.annotation.*;

/** Login status and decimal account identifier. */
public final class GetInstanceOnlineStatusOutput {
    /** True when a managed account is logged in. */
    public final boolean isOnline;

    /** Decimal account identifier, empty when offline. */
    public final String accountID;

    /** Restore the instance status from Dex. */
    @JsonCreator
    public GetInstanceOnlineStatusOutput(
            @JsonProperty("isOnline") boolean isOnline,
            @JsonProperty("accountID") String accountID) {
        this.isOnline = isOnline;
        this.accountID = accountID;
    }
}
