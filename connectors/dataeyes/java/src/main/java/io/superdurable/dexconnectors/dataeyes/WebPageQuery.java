// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dataeyes;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class WebPageQuery implements Query<ReadWebPageInput, ReadWebPageOutput> {
    private final DataEyesClient client;
    private final QueryDefinition definition;

    WebPageQuery(DataEyesClient client) {
        this.client = client;
        definition = DataEyesClient.definition("readWebPage", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<ReadWebPageOutput> invoke(Call call, ReadWebPageInput input)
            throws InterruptedException {
        if (input == null || !isPublicPageUrl(input.url))
            return failed("defect", FailureKind.VALIDATION, "Invalid public HTTPS page URL");
        try {
            SecretString key = client.readingKey(call);
            try (ProviderHttpResponse response = client.readPage(input.url, key)) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
                if (status == 408 || status > 500) return retry(FailureKind.AVAILABILITY, delay);
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException oversized) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Response exceeded configured limit");
                }
                PageEnvelope page = decode(body);
                Long code = page == null ? null : page.code;
                if (status == 500) {
                    if (code != null && definitePageOutcome(code)) return rejected();
                    return retry(FailureKind.AVAILABILITY, delay);
                }
                if (code != null && code != 0) {
                    if (code == 32002 || code == 50001)
                        return retry(FailureKind.AVAILABILITY, delay);
                    return rejected();
                }
                if (status != 200)
                    return failed(
                            "providerRejected",
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : FailureKind.PROVIDER_REJECTION,
                            "DataEyes rejected the read");
                if (page == null
                        || code == null
                        || page.markdown == null
                        || bytes(page.title) > 1000
                        || bytes(page.markdown) > 100000
                        || page.title.contains(key.reveal())
                        || page.markdown.contains(key.reveal()))
                    return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid page content");
                return QueryAttempt.branch(
                        "found",
                        new ReadWebPageOutput(page.title, page.markdown),
                        Receipt.empty(),
                        null);
            }
        } catch (DataEyesClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<ReadWebPageOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ReadWebPageOutput("", ""),
                Receipt.empty(),
                new Failure(kind, "dataeyes", "readWebPage", message));
    }

    private QueryAttempt<ReadWebPageOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "dataeyes", "readWebPage", "DataEyes request failed"), delay);
    }

    private QueryAttempt<ReadWebPageOutput> rejected() {
        return failed(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                "DataEyes could not read this page");
    }

    private static boolean definitePageOutcome(long code) {
        return code == 32000 || code == 32001 || code == 32003 || code == 32004;
    }

    private static boolean isPublicPageUrl(String value) {
        if (value == null
                || bytes(value) > 2048
                || !value.equals(value.trim())
                || value.indexOf('?') >= 0
                || value.indexOf('#') >= 0) return false;
        try {
            java.net.URI uri = new java.net.URI(value.replace(" ", "%20"));
            String host = uri.getHost();
            return "https".equalsIgnoreCase(uri.getScheme())
                    && uri.getUserInfo() == null
                    && host != null
                    && host.contains(".")
                    && host.matches("[a-zA-Z0-9.-]+")
                    && !host.matches("[0-9.]+")
                    && (uri.getPort() == -1 || uri.getPort() == 443);
        } catch (java.net.URISyntaxException invalid) {
            return false;
        }
    }

    private static int bytes(String value) {
        return value.getBytes(StandardCharsets.UTF_8).length;
    }

    private static final class PageEnvelope {
        final Long code;
        final String title;
        final String markdown;

        PageEnvelope(Long code, String title, String markdown) {
            this.code = code;
            this.title = title;
            this.markdown = markdown;
        }
    }

    private static PageEnvelope decode(byte[] bytes) {
        try {
            JsonNode wire = DataEyesClient.JSON.readTree(new String(bytes, StandardCharsets.UTF_8));
            JsonNode code = field(wire, "code");
            if (code.isValueNode()
                    && !code.isNull()
                    && (!code.isIntegralNumber() || !code.canConvertToLong())) return null;
            if (code.isContainerNode()) return null;
            Long value = code.isIntegralNumber() ? code.longValue() : null;
            JsonNode data = field(wire, "data");
            if (data.isNull() || data.isMissingNode()) return new PageEnvelope(value, "", null);
            JsonNode metadata = field(data, "metadata");
            String title =
                    metadata.isNull() || metadata.isMissingNode() ? "" : text(metadata, "title");
            JsonNode markdown = field(data, "markdown");
            if (!(markdown.isTextual() || markdown.isNull() || markdown.isMissingNode()))
                return null;
            return new PageEnvelope(value, title, markdown.textValue());
        } catch (IOException | IllegalArgumentException malformed) {
            return null;
        }
    }

    private static JsonNode field(JsonNode wire, String key) {
        JsonNode result = com.fasterxml.jackson.databind.node.MissingNode.getInstance();
        if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
        Iterator<Map.Entry<String, JsonNode>> fields = wire.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> entry = fields.next();
            if (entry.getKey().equalsIgnoreCase(key)) result = entry.getValue();
        }
        return result;
    }

    private static String text(JsonNode wire, String key) {
        JsonNode value = field(wire, key);
        if (value.isMissingNode() || value.isNull()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException();
        return value.textValue();
    }
}
