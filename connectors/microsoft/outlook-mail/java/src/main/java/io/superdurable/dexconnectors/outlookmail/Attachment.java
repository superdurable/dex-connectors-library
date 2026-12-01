// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Metadata for a message attachment. Attachment content is excluded. */
public final class Attachment {
    /** Microsoft Graph attachment ID. */
    public final String id;
    /** File or attached Outlook item name. */
    public final String name;
    /** Media type, when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String contentType;
    /** Size in bytes. */
    public final long sizeBytes;
    /** Whether the attachment appears in the message body. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isInline;
    /** Graph attachment kind: file, item, or reference. */
    public final String kind;

    /**
     * Construct the response value.
     *
     * @param id Microsoft Graph attachment ID.
     * @param name File or attached Outlook item name.
     * @param contentType Media type, when available.
     * @param sizeBytes Size in bytes.
     * @param isInline Whether the attachment appears in the message body.
     * @param kind Graph attachment kind: file, item, or reference.
     */
    @JsonCreator
    public Attachment(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("contentType") String contentType,
            @JsonProperty("sizeBytes") long sizeBytes,
            @JsonProperty("isInline") boolean isInline,
            @JsonProperty("kind") String kind) {
        this.id = id;
        this.name = name;
        this.contentType = contentType;
        this.sizeBytes = sizeBytes;
        this.isInline = isInline;
        this.kind = kind;
    }
}
