// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.aqara;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListDevicesInput selects one bounded page from the authorized account's devices. */
public final class ListDevicesInput {
    /** PageNum is a one-based page number; zero selects page one. */
    public final long pageNum;

    /** PageSize is a count from 1 to 100; zero selects Aqara's documented default of 50. */
    public final long pageSize;

    /** Construct a typed ListDevicesInput value. */
    @JsonCreator
    public ListDevicesInput(
            @JsonProperty("pageNum") long pageNum, @JsonProperty("pageSize") long pageSize) {
        this.pageNum = pageNum;
        this.pageSize = pageSize;
    }
}
