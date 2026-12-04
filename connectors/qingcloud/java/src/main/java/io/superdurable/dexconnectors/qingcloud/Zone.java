// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qingcloud;

import com.fasterxml.jackson.annotation.*;

/** The provider identifier and availability of an accessible IaaS zone. */
public final class Zone {
    /** QingCloud zone identifier. */
    public final String zoneId;

    /** Provider status, one of active, faulty and defunct. */
    public final String status;

    /** Construct a zone from its provider fields. */
    @JsonCreator
    public Zone(@JsonProperty("zoneId") String zoneId, @JsonProperty("status") String status) {
        this.zoneId = zoneId;
        this.status = status;
    }
}
