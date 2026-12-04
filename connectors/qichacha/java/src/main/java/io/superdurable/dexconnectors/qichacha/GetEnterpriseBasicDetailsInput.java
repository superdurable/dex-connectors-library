// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qichacha;

import com.fasterxml.jackson.annotation.*;

/** Input to the getEnterpriseBasicDetails query. */
public final class GetEnterpriseBasicDetailsInput {
    /** Exact enterprise name or unified social credit code, at most 1000 UTF-8 bytes. */
    public final String keyword;

    /** Construct the GetEnterpriseBasicDetailsInput wire value. */
    @JsonCreator
    public GetEnterpriseBasicDetailsInput(@JsonProperty("keyword") String keyword) {
        this.keyword = keyword == null ? "" : keyword;
    }
}
