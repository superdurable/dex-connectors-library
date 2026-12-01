// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListFunctionsInput selects a bounded page of functions in the configured Region. */
public final class ListFunctionsInput {
    /** Marker resumes from a prior page's NextMarker; blank starts at the beginning. */
    public final String marker;

    /** MaxItems requests 1 to 50 functions; zero uses AWS's page size. */
    public final int maxItems;

    /** Construct the durable ListFunctionsInput value. */
    @JsonCreator
    public ListFunctionsInput(
            @JsonProperty("marker") String marker, @JsonProperty("maxItems") int maxItems) {
        this.marker = marker == null ? "" : marker;
        this.maxItems = maxItems;
    }
}
