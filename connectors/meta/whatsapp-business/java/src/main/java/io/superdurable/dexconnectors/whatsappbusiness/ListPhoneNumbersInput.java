// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import com.fasterxml.jackson.annotation.*;

/** Identifies a WhatsApp Business Account and one continuation cursor. */
public final class ListPhoneNumbersInput {
    /** Numeric WhatsApp Business Account ID. */
    public final String businessAccountId;

    /** Opaque cursor from a preceding page, or empty to start. */
    public final String after;

    /** Construct the ListPhoneNumbersInput value. */
    @JsonCreator
    public ListPhoneNumbersInput(
            @JsonProperty("businessAccountId") String businessAccountId,
            @JsonProperty("after") String after) {
        this.businessAccountId = businessAccountId == null ? "" : businessAccountId;
        this.after = after == null ? "" : after;
    }
}
