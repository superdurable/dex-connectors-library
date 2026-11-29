// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.baishancloud;

import com.fasterxml.jackson.annotation.*;

/** CDN domain details. */
public final class DomainDetail {
    /** Provider domain identifier. */
    public final String id;

    /** CDN domain name. */
    public final String domain;

    /** Acceleration service type. */
    public final String type;

    /** Service status. */
    public final String status;

    /** Assigned DNS alias. */
    public final String cname;

    /** Restore the domain fields from Dex. */
    @JsonCreator
    public DomainDetail(
            @JsonProperty("id") String id,
            @JsonProperty("domain") String domain,
            @JsonProperty("type") String type,
            @JsonProperty("status") String status,
            @JsonProperty("cname") String cname) {
        this.id = id;
        this.domain = domain;
        this.type = type;
        this.status = status;
        this.cname = cname;
    }
}
