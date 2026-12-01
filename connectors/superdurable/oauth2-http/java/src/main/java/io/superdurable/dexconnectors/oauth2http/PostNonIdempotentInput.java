// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** One POST to the connection's API that may take effect at most once per Step execution. */
public final class PostNonIdempotentInput {
    /** Path under the connection's API base. Set exactly one of path and URL. */
    public final String path;

    /** Absolute URL on the connection's API origin. Set exactly one of path and URL. */
    public final String url;

    /** Extra query values, retaining order within each parameter name. */
    public final Map<String, List<String>> query;

    /** Extra provider headers. Connection-owned and transport-owned names are reserved. */
    public final Map<String, String> headers;

    /** UTF-8 request body, bounded by the connection. Blank sends an empty body. */
    public final String body;

    /** Construct a POST with absent strings and collections treated as empty. */
    @JsonCreator
    public PostNonIdempotentInput(
            @JsonProperty("path") String path,
            @JsonProperty("url") String url,
            @JsonProperty("query") Map<String, List<String>> query,
            @JsonProperty("headers") Map<String, String> headers,
            @JsonProperty("body") String body) {
        SendRequestInput request =
                new SendRequestInput("POST", path, url, query, headers, body, "");
        this.path = request.path;
        this.url = request.url;
        this.query = request.query;
        this.headers = request.headers;
        this.body = request.body;
    }
}
