// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fofa;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** One indexed public host, IP address, and port. */
public final class DomainAsset {
    /** Indexed hostname or URL. */
    public final String host;
    /** Textual IPv4 or IPv6 address. */
    public final String ipAddress;
    /** Port from 1 through 65535. */
    public final int port;

    /**
     * Create the DomainAsset value.
     *
     * @param host Indexed hostname or URL.
     * @param ipAddress Textual IPv4 or IPv6 address.
     * @param port Port from 1 through 65535.
     */
    @JsonCreator
    public DomainAsset(
            @JsonProperty("host") String host,
            @JsonProperty("ipAddress") String ipAddress,
            @JsonProperty("port") int port) {
        this.host = host;
        this.ipAddress = ipAddress;
        this.port = port;
    }
}
