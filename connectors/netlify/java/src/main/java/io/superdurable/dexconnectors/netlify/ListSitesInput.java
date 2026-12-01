// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListSitesInput requests the default Netlify sites page. */
public final class ListSitesInput {
    /** Construct the ListSitesInput value. */
    @JsonCreator
    public ListSitesInput() {}

    @JsonValue
    private Map<String, Object> fields() {
        return Collections.emptyMap();
    }
}
