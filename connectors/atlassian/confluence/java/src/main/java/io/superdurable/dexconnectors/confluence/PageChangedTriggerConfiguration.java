// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Space selection persisted for a Confluence pageChanged binding. */
@JsonInclude(JsonInclude.Include.NON_EMPTY)
public final class PageChangedTriggerConfiguration {
    /** Numeric space ID for display. */
    public final String spaceId;
    /** Space key, such as OPS. Blank watches every visible space. */
    public final String spaceKey;
    /** Space display name. */
    public final String spaceName;

    /** Construct the selection saved by the Confluence space picker. */
    @JsonCreator
    public PageChangedTriggerConfiguration(@JsonProperty("spaceId") String spaceId,
            @JsonProperty("spaceKey") String spaceKey, @JsonProperty("spaceName") String spaceName) {
        this.spaceId = spaceId == null ? "" : spaceId;
        this.spaceKey = spaceKey == null ? "" : spaceKey;
        this.spaceName = spaceName == null ? "" : spaceName;
        if (!this.spaceKey.isEmpty() && !ConfluencePages.isSpaceKey(this.spaceKey))
            throw new IllegalArgumentException("pageChanged spaceKey must be a Confluence space key without surrounding whitespace");
    }
}
