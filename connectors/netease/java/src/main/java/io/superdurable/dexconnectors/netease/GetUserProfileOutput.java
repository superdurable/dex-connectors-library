// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netease;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Public Yunxin IM account profile. */
public final class GetUserProfileOutput {
    /** Registered IM account ID. */
    public final String accountId;

    /** Public nickname, empty when absent. */
    public final String name;

    /** Restore the provider identity from a Dex result. */
    @JsonCreator
    public GetUserProfileOutput(
            @JsonProperty("accountId") String accountId, @JsonProperty("name") String name) {
        this.accountId = accountId;
        this.name = name;
    }
}
