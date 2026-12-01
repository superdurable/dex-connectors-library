// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** One bounded page of WhatsApp business phone numbers. */
public final class PhoneNumbersPage {
    /** Numbers in provider order. */
    public final List<BusinessPhoneNumber> numbers;

    /** Continuation cursor, empty when absent. */
    public final String nextCursor;

    /** Construct the PhoneNumbersPage value. */
    @JsonCreator
    public PhoneNumbersPage(
            @JsonProperty("numbers") List<BusinessPhoneNumber> numbers,
            @JsonProperty("nextCursor") String nextCursor) {
        this.numbers = Collections.unmodifiableList(new ArrayList<>(numbers));
        this.nextCursor = nextCursor;
    }
}
