// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Account metadata safe to persist in Dex. */
public final class AccountSummary {
    /** Plaid account identifier. */
    public final String id;

    /** Provider account type. */
    public final String type;

    /** Provider subtype, empty when unavailable. */
    public final String subtype;

    /**
     * Restore the declared fields from a Dex payload.
     *
     * @param id Plaid account identifier.
     * @param type Provider account type.
     * @param subtype Provider subtype, empty when unavailable.
     */
    @JsonCreator
    public AccountSummary(
            @JsonProperty("id") String id,
            @JsonProperty("type") String type,
            @JsonProperty("subtype") String subtype) {
        this.id = id;
        this.type = type;
        this.subtype = subtype;
    }
}
