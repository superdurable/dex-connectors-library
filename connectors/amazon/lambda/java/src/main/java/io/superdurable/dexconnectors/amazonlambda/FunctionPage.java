// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** FunctionPage contains one page of function identities and its continuation marker. */
public final class FunctionPage {
    /** Functions are the identities returned in this page. */
    public final java.util.List<FunctionDetails> functions;

    /** NextMarker resumes the next page; blank means the list is complete. */
    public final String nextMarker;

    /** Construct the durable FunctionPage value. */
    @JsonCreator
    public FunctionPage(
            @JsonProperty("functions") java.util.List<FunctionDetails> functions,
            @JsonProperty("nextMarker") String nextMarker) {
        this.functions =
                functions == null
                        ? java.util.Collections.emptyList()
                        : java.util.Collections.unmodifiableList(
                                new java.util.ArrayList<>(functions));
        this.nextMarker = nextMarker == null ? "" : nextMarker;
    }
}
