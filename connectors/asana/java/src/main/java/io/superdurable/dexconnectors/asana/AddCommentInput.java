// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

/** AddCommentInput describes one comment on one task. */
public final class AddCommentInput {
    /** TaskID is the task's gid. */
    @JsonProperty("taskId")
    public final String taskId;

    /**
     * Text is the plain-text comment, at most 65536 characters; line breaks are kept and the text
     * is never read as markup.
     */
    @JsonProperty("text")
    public final String text;

    /** Construct AddCommentInput from its wire fields. */
    @JsonCreator
    public AddCommentInput(
            @JsonProperty("taskId") String taskId, @JsonProperty("text") String text) {
        this.taskId = taskId == null ? "" : taskId;
        this.text = text == null ? "" : text;
    }
}
