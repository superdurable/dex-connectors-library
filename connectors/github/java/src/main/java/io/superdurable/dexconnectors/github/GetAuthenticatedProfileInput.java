// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonAutoDetect;

/** Read the account bound to the chosen GitHub connection. */
@JsonAutoDetect
public final class GetAuthenticatedProfileInput {
    /** Construct the typed value. */
    public GetAuthenticatedProfileInput() {
    }
}
