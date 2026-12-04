// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** One repeat-safe request to the connection's API. Exactly one of path and URL is required. */
public final class SendRequestInput {
    /** GET, HEAD, OPTIONS, POST, PUT, PATCH, or DELETE. Blank selects GET. */
    public final String method;

    /** Path starting with one slash, appended to the connection's API base path. */
    public final String path;

    /** Absolute request URL on the connection's API origin. */
    public final String url;

    /** Extra query values, retaining order within each parameter name. */
    public final Map<String, List<String>> query;

    /** Extra HTTP headers. Connection-owned and transport-owned names are reserved. */
    public final Map<String, String> headers;

    /** UTF-8 request body, bounded by the connection. GET and HEAD require an empty body. */
    public final String body;

    /** Optional header carrying the same Dex call ID on every attempt. */
    public final String idempotencyKeyHeader;

    /** Construct a request with absent strings and collections treated as empty. */
    @JsonCreator
    public SendRequestInput(
            @JsonProperty("method") String method,
            @JsonProperty("path") String path,
            @JsonProperty("url") String url,
            @JsonProperty("query") Map<String, List<String>> query,
            @JsonProperty("headers") Map<String, String> headers,
            @JsonProperty("body") String body,
            @JsonProperty("idempotencyKeyHeader") String idempotencyKeyHeader) {
        this.method = method == null ? "" : method;
        this.path = path == null ? "" : path;
        this.url = url == null ? "" : url;
        Map<String, List<String>> queryValues = new LinkedHashMap<>();
        if (query != null) {
            query.forEach(
                    (key, values) ->
                            queryValues.put(
                                    key,
                                    values == null
                                            ? Collections.emptyList()
                                            : Collections.unmodifiableList(
                                                    new ArrayList<>(values))));
        }
        this.query = Collections.unmodifiableMap(queryValues);
        this.headers =
                headers == null
                        ? Collections.emptyMap()
                        : Collections.unmodifiableMap(new LinkedHashMap<>(headers));
        this.body = body == null ? "" : body;
        this.idempotencyKeyHeader = idempotencyKeyHeader == null ? "" : idempotencyKeyHeader;
    }
}
