// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Read the Item bound to the connection. */
public final class GetItemInput {
    /** Select the Item using the named connection. */
    public GetItemInput() {}

    @JsonValue
    private Map<String, Object> fields() {
        return Collections.emptyMap();
    }
}
