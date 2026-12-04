// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** A plain-text comment on a Trello card. */
public final class AddCommentInput {
    /** Target card ID. */
    public final String cardId;

    /** Comment, up to 16,384 characters. Line breaks are retained. */
    public final String text;

    /** Construct a AddCommentInput from its wire fields. */
    @JsonCreator
    public AddCommentInput(
            @JsonProperty("cardId") String cardId, @JsonProperty("text") String text) {
        this.cardId = cardId == null ? "" : cardId;
        this.text = text == null ? "" : text;
    }
}
