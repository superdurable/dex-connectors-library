// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jiguang;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Read the application tag names in provider order. */
public final class ApplicationTags {
    /** Tag names in provider order. */
    public final List<String> tags;

    /** Construct the ApplicationTags wire value. */
    @JsonCreator
    public ApplicationTags(@JsonProperty("tags") List<String> tags) {
        this.tags = tags == null ? Collections.emptyList() : tags;
    }
}
