// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lixinger;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Matching companies in provider order. */
public final class ListStockCompaniesOutput {
    /** Matching listings. An empty page contains no matches. */
    public final List<StockCompany> companies;

    /** Construct the value passed through Dex. */
    @JsonCreator
    public ListStockCompaniesOutput(@JsonProperty("companies") List<StockCompany> companies) {
        this.companies =
                companies == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(companies));
    }
}
