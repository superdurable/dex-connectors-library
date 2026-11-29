// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.easyapi;

import com.fasterxml.jackson.annotation.*;

/** Select an authorized invoicing company. */
public final class QueryShopInput {
    /** Uppercase alphanumeric taxpayer identification number. */
    public final String taxNumber;

    /** Construct QueryShopInput from its wire fields. */
    @JsonCreator
    public QueryShopInput(@JsonProperty("taxNumber") String taxNumber) {
        this.taxNumber = taxNumber;
    }
}
