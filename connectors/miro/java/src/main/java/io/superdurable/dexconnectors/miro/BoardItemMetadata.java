// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.annotation.JsonInclude;

/** Item identity, type and visible content. */
public final class BoardItemMetadata {
    /** Stable Miro item ID. */
    public final String id;
    /** Provider item type, such as sticky_note. */
    public final String type;
    /** Optional text or HTML supplied by Miro. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String content;

    /**
     * Construct this value from its Miro fields.
     *
     * @param id Stable Miro item ID.
     * @param type Provider item type, such as sticky_note.
     * @param content Optional text or HTML supplied by Miro.
     */
    @JsonCreator
    public BoardItemMetadata(
            @JsonProperty("id") String id,
            @JsonProperty("type") String type,
            @JsonProperty("content") String content) {
        this.id = id == null ? "" : id;
        this.type = type == null ? "" : type;
        this.content = content == null ? "" : content;
    }
}
