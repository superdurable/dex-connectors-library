// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lixinger;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** One to one hundred distinct six-digit stock codes. */
public final class ListStockCompaniesInput {
    /** Codes without exchange prefixes, in request order. */
    public final List<String> stockCodes;

    /** Construct the value passed through Dex. */
    @JsonCreator
    public ListStockCompaniesInput(@JsonProperty("stockCodes") List<String> stockCodes) {
        this.stockCodes =
                stockCodes == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(stockCodes));
    }
}
