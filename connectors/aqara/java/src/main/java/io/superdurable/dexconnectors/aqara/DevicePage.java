// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.aqara;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** DevicePage contains one page and the provider's total matching count. */
public final class DevicePage {
    /** TotalCount is the provider's total device count. */
    public final long totalCount;

    /** PageNum is the one-based page number requested. */
    public final long pageNum;

    /** PageSize is the page size requested. */
    public final long pageSize;

    /** Devices contains no more than PageSize entries. */
    public final List<Device> devices;

    /** Construct a typed DevicePage value. */
    @JsonCreator
    public DevicePage(
            @JsonProperty("totalCount") long totalCount,
            @JsonProperty("pageNum") long pageNum,
            @JsonProperty("pageSize") long pageSize,
            @JsonProperty("devices") List<Device> devices) {
        this.totalCount = totalCount;
        this.pageNum = pageNum;
        this.pageSize = pageSize;
        this.devices =
                (devices == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(devices)));
    }
}
