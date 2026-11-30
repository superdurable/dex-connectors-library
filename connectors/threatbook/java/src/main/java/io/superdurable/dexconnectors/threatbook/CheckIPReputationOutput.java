// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.threatbook;

import com.fasterxml.jackson.annotation.*;

/** A verdict and its bounded threat labels. */
public final class CheckIPReputationOutput {
  /** Inbound-risk verdict. */
  public final boolean isMalicious;

  /** Confidence level when supplied. */
  public final String confidenceLevel;

  /** Severity level when supplied. */
  public final String severity;

  /** At most twenty threat-type labels. */
  public final java.util.List<String> judgments;

  /** Construct a verdict and its bounded threat labels. */
  @JsonCreator
  public CheckIPReputationOutput(
      @JsonProperty("isMalicious") boolean isMalicious,
      @JsonProperty("confidenceLevel") String confidenceLevel,
      @JsonProperty("severity") String severity,
      @JsonProperty("judgments") java.util.List<String> judgments) {
    this.isMalicious = isMalicious;
    this.confidenceLevel = confidenceLevel;
    this.severity = severity;
    this.judgments = judgments;
  }
}
