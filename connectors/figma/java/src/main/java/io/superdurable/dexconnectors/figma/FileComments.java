// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** Selected comments for a Figma file. */
public final class FileComments {
    /** File comments in provider order. */
    public final List<FileComment> comments;

    /** Construct the FileComments value used by Dex Flows. */
    @JsonCreator
    public FileComments(@JsonProperty("comments") List<FileComment> comments) {
        this.comments = comments;
    }
}
