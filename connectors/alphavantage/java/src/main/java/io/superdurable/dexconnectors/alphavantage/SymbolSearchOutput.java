// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** SymbolSearchOutput contains the provider's best matching symbols. */
public final class SymbolSearchOutput {
    /** Matches are ordered by provider relevance. */
    public final List<SymbolMatch> matches;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param matches Matches are ordered by provider relevance.
     */
    @JsonCreator
    public SymbolSearchOutput(@JsonProperty("matches") List<SymbolMatch> matches) {
        this.matches = matches;
    }
}
