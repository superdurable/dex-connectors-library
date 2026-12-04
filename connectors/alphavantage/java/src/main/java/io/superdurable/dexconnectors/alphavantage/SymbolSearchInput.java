// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

/** SymbolSearchInput supplies company or ticker keywords to search. */
public final class SymbolSearchInput {
    /** Keywords is a nonblank company name or partial ticker. */
    public final String keywords;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param keywords Keywords is a nonblank company name or partial ticker.
     */
    @JsonCreator
    public SymbolSearchInput(@JsonProperty("keywords") String keywords) {
        this.keywords = keywords == null ? "" : keywords;
    }
}
