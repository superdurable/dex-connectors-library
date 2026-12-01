// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import com.fasterxml.jackson.annotation.*;

/** Typed GetPinInput for Pinterest board and Pin queries. */
public final class GetPinInput {
    /** Numeric Pin identity. */
    public final String pinId;

    /** Construct the GetPinInput value. */
    @JsonCreator
    public GetPinInput(@JsonProperty("pinId") String pinId) {
        this.pinId = pinId == null ? "" : pinId;
    }
}
