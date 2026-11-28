// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tianyancha;

import com.fasterxml.jackson.annotation.*;

/** Input to the getCompanyProfile query. */
public final class GetCompanyProfileInput {
    /** Company name, registration number, credit code, or provider identifier. */
    public final String keyword;

    /** Construct the GetCompanyProfileInput wire value. */
    @JsonCreator
    public GetCompanyProfileInput(@JsonProperty("keyword") String keyword) {
        this.keyword = keyword == null ? "" : keyword;
    }
}
