// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** The resulting issue labels. Definite failures carry the requested number and an empty array. */
public final class ReplacedIssueLabels {
    /** Issue number within the repository. */
    public final long number;
    /** Label names returned by GitHub, each bounded to 256 bytes. */
    public final List<String> labels;
    /** Web URL derived from the GitHub.com or GitHub Enterprise API base when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String url;

    /** Construct the typed value. */
    @JsonCreator
    public ReplacedIssueLabels(
            @JsonProperty("number") long number,
            @JsonProperty("labels") List<String> labels,
            @JsonProperty("url") String url) {
        this.number = number;
        this.labels = labels == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(labels));
        this.url = url == null ? "" : url;
    }
}
