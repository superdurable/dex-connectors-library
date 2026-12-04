// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** GetCompanyInput selects the company for the connected Harvest account. */
@JsonAutoDetect(fieldVisibility = JsonAutoDetect.Visibility.ANY)
public final class GetCompanyInput {
    /** Construct the Harvest GetCompanyInput value. */
    @JsonCreator
    public GetCompanyInput() {}
}
