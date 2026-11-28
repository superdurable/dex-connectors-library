// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.doc2x;

import com.fasterxml.jackson.annotation.*;

/** Input to the getParseStatus query. */
public final class GetParseStatusInput {
    /** Opaque uid returned by PDF preupload. */
    public final String uid;

    /** Construct the GetParseStatusInput wire value. */
    @JsonCreator
    public GetParseStatusInput(@JsonProperty("uid") String uid) {
        this.uid = uid == null ? "" : uid;
    }
}
