// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** A requested card ID and the confirmed card, when updated. */
public final class UpdateCardOutput {
    /** Requested card ID. */
    public final String cardId;

    /** Card read after applying the update. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Card card;

    /** Construct a UpdateCardOutput from its wire fields. */
    @JsonCreator
    public UpdateCardOutput(
            @JsonProperty("cardId") String cardId, @JsonProperty("card") Card card) {
        this.cardId = cardId == null ? "" : cardId;
        this.card = card;
    }
}
