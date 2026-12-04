// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** PullRequestFile is one file changed by a pull request, with a bounded patch. */
public final class PullRequestFile {
    /** Filename is the file's repository path after the change. */
    public final String filename;
    /** PreviousFilename is the file's path before a rename, or empty. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String previousFilename;
    /** Status is GitHub's change status, such as added, modified, removed, or renamed. */
    public final String status;
    /** Additions is the number of added lines. */
    public final long additions;
    /** Deletions is the number of removed lines. */
    public final long deletions;
    /** Changes is the number of changed lines. */
    public final long changes;
    /** Patch is the beginning of the file's unified diff, bounded by the maxPatchCharacters configuration field. GitHub omits the patch for a binary or very large file, which leaves Patch empty. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String patch;
    /** PatchTruncated reports that Patch omits the end of GitHub's patch. */
    public final boolean patchTruncated;

    /** Construct the typed value. */
    @JsonCreator
    public PullRequestFile(
            @JsonProperty("filename") String filename,
            @JsonProperty("previousFilename") String previousFilename,
            @JsonProperty("status") String status,
            @JsonProperty("additions") long additions,
            @JsonProperty("deletions") long deletions,
            @JsonProperty("changes") long changes,
            @JsonProperty("patch") String patch,
            @JsonProperty("patchTruncated") boolean patchTruncated) {
        this.filename = filename == null ? "" : filename;
        this.previousFilename = previousFilename == null ? "" : previousFilename;
        this.status = status == null ? "" : status;
        this.additions = additions;
        this.deletions = deletions;
        this.changes = changes;
        this.patch = patch == null ? "" : patch;
        this.patchTruncated = patchTruncated;
    }
}
