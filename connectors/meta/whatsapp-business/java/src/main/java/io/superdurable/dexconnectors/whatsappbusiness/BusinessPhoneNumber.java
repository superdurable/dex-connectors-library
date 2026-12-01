// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** One registered phone number visible to the connected system user. */
public final class BusinessPhoneNumber {
    /** Numeric Meta phone-number ID. */
    public final String id;

    /** Verified business display name. */
    public final String verifiedName;

    /** Provider-formatted telephone number. */
    public final String displayPhoneNumber;

    /** Construct the BusinessPhoneNumber value. */
    @JsonCreator
    public BusinessPhoneNumber(
            @JsonProperty("id") String id,
            @JsonProperty("verifiedName") String verifiedName,
            @JsonProperty("displayPhoneNumber") String displayPhoneNumber) {
        this.id = id;
        this.verifiedName = verifiedName;
        this.displayPhoneNumber = displayPhoneNumber;
    }
}
