// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.yuandian;

import com.fasterxml.jackson.annotation.*;

/** Input to the getCompanyProfile query. */
public final class GetCompanyProfileInput {
    /** 18-character uppercase unified social credit code. */
    public final String creditCode;

    /** Construct the GetCompanyProfileInput wire value. */
    @JsonCreator
    public GetCompanyProfileInput(@JsonProperty("creditCode") String creditCode) {
        this.creditCode = creditCode == null ? "" : creditCode;
    }
}
