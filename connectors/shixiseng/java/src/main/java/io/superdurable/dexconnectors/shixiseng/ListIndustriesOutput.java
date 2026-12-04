// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shixiseng;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** Public industry filter labels in provider order. */
public final class ListIndustriesOutput {
    /** Industry names returned by the merchant API. */
    public final List<String> industries;

    /** Construct the output with the supplied ordered list. */
    @JsonCreator
    public ListIndustriesOutput(@JsonProperty("industries") List<String> industries) {
        this.industries = industries;
    }
}
