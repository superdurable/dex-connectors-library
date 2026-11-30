// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import com.fasterxml.jackson.annotation.*;

/** One custom email header. */
public final class MessageHeader {
    /** Header name without the Mailgun prefix. */
    public final String name;

    /** Header value without line breaks. */
    public final String value;

    /** Construct the MessageHeader value. */
    @JsonCreator
    public MessageHeader(@JsonProperty("name") String name, @JsonProperty("value") String value) {
        this.name = name == null ? "" : name;
        this.value = value == null ? "" : value;
    }
}
