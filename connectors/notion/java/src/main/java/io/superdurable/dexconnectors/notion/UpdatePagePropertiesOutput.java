// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** The page returned after its properties are updated. */
public final class UpdatePagePropertiesOutput {
    /** Updated page. Empty on terminal failures. */
    public final NotionPage page;

    /** Restore the returned page from the Flow result. */
    @JsonCreator
    public UpdatePagePropertiesOutput(@JsonProperty("page") NotionPage page) {
        this.page = page;
    }
}
