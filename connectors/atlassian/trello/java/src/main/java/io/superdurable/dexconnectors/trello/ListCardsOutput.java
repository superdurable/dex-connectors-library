// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** A scanned page with its locally filtered cards. */
public final class ListCardsOutput {
    /** The matching cards. */
    public final List<Card> cards;

    /** Number of cards scanned before applying the due filters. */
    public final int scannedCardCount;

    /** Cursor for the next request. Empty means this page was short. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextBefore;

    /** Construct a ListCardsOutput from its wire fields. */
    @JsonCreator
    public ListCardsOutput(
            @JsonProperty("cards") List<Card> cards,
            @JsonProperty("scannedCardCount") int scannedCardCount,
            @JsonProperty("nextBefore") String nextBefore) {
        this.cards =
                cards == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(cards));
        this.scannedCardCount = scannedCardCount;
        this.nextBefore = nextBefore == null ? "" : nextBefore;
    }
}
