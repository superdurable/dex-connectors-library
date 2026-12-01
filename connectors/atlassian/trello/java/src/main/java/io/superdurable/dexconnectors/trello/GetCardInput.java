// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** One card lookup. */
public final class GetCardInput {
    /** 24-character Trello card ID. */
    public final String cardId;

    /** Construct a GetCardInput from its wire fields. */
    @JsonCreator
    public GetCardInput(@JsonProperty("cardId") String cardId) {
        this.cardId = cardId == null ? "" : cardId;
    }
}
