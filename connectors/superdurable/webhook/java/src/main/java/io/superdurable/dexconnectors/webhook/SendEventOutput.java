// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import com.fasterxml.jackson.annotation.*;

/** Stable delivery identifier and receiver status, without the request or response body. */
public final class SendEventOutput {
    /** Standard Webhooks identifier reused across attempts. */
    public final String webhookId;

    /** HTTP status, omitted when no response arrived. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Integer statusCode;

    /** Construct a delivery result. */
    @JsonCreator
    public SendEventOutput(
            @JsonProperty("webhookId") String webhookId,
            @JsonProperty("statusCode") Integer statusCode) {
        this.webhookId = webhookId;
        this.statusCode = statusCode;
    }
}
