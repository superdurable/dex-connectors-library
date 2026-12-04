// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.submail;

import com.fasterxml.jackson.annotation.*;

/** Decimal SMS credit counts in the provider's original precision. */
public final class SMSBalance {
    /** General SMS credits. */
    public final String generalCredits;

    /** Transactional SMS credits. */
    public final String transactionalCredits;

    /** Reconstruct the two balance strings returned by SUBMAIL. */
    @JsonCreator
    public SMSBalance(
            @JsonProperty("generalCredits") String generalCredits,
            @JsonProperty("transactionalCredits") String transactionalCredits) {
        this.generalCredits = generalCredits;
        this.transactionalCredits = transactionalCredits;
    }
}
