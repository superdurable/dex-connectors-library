// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiniu;

import com.fasterxml.jackson.annotation.*;

/** Provider result for the bucket list. */
public final class ListBucketsOutput {
    /** Bucket names in provider order, including an empty list for accounts without buckets. */
    public final java.util.List<String> buckets;

    /** Construct the result from the names returned by Qiniu. */
    @JsonCreator
    public ListBucketsOutput(@JsonProperty("buckets") java.util.List<String> buckets) {
        this.buckets = java.util.Collections.unmodifiableList(new java.util.ArrayList<>(buckets));
    }
}
