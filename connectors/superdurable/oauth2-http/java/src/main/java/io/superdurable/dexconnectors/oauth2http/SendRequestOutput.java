// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import com.fasterxml.jackson.annotation.*;

/** Bounded and credential-redacted HTTP response. */
public final class SendRequestOutput {
    /** Provider HTTP status, or zero if the operation could not contact the provider. */
    public final int statusCode;

    /** Short printable response media type, or empty. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String contentType;

    /** Redacted response body encoded as UTF-8 text or Base64. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String body;

    /** Indicates the body needed Base64 because it was not UTF-8. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean bodyIsBase64;

    /** Indicates that the response exceeded the configured byte limit. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean bodyTruncated;

    /** Restore an HTTP response from its transport-independent representation. */
    @JsonCreator
    public SendRequestOutput(
            @JsonProperty("statusCode") int statusCode,
            @JsonProperty("contentType") String contentType,
            @JsonProperty("body") String body,
            @JsonProperty("bodyIsBase64") boolean bodyIsBase64,
            @JsonProperty("bodyTruncated") boolean bodyTruncated) {
        this.statusCode = statusCode;
        this.contentType = contentType == null ? "" : contentType;
        this.body = body == null ? "" : body;
        this.bodyIsBase64 = bodyIsBase64;
        this.bodyTruncated = bodyTruncated;
    }
}
