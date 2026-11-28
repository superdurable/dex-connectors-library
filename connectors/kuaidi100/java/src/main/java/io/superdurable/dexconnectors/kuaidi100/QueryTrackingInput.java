// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidi100;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Identifiers for one authorized waybill. */
public final class QueryTrackingInput {
    /** CarrierCode is the lowercase code from Kuaidi100's official carrier-code table. */
    public final String carrierCode;

    /** TrackingNumber is the 6–32 character carrier waybill number. */
    public final String trackingNumber;

    /**
     * Phone is the sender or recipient phone for carriers such as SF Express and ZTO; it is never
     * returned.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String phone;

    /** Construct the QueryTrackingInput wire value. */
    @JsonCreator
    public QueryTrackingInput(
            @JsonProperty("carrierCode") String carrierCode,
            @JsonProperty("trackingNumber") String trackingNumber,
            @JsonProperty("phone") String phone) {
        this.carrierCode = carrierCode == null ? "" : carrierCode;
        this.trackingNumber = trackingNumber == null ? "" : trackingNumber;
        this.phone = phone == null ? "" : phone;
    }
}
