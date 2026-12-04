// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chinaz;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;
import java.util.regex.Pattern;

final class SiteTDKQuery implements Query<GetSiteTDKInput, SiteTDK> {
    private final ChinazClient client;
    private final QueryDefinition definition;
    private static final Pattern LABEL = Pattern.compile("[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?");

    SiteTDKQuery(ChinazClient client) {
        this.client = client;
        definition = ChinazClient.definition("getSiteTDK", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<SiteTDK> invoke(Call call, GetSiteTDKInput input)
            throws InterruptedException {
        if (input == null || !validDomain(input.domain))
            return failed("defect", FailureKind.VALIDATION, "Invalid site domain");
        try {
            String key = client.resolveToken(call);
            try (ProviderHttpResponse response = client.send(key, input.domain)) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
                if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException tooLarge) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Site response exceeded byte limit");
                }
                if (status != 200) return rejected(rejectionKind(status));
                try {
                    JsonNode root =
                            ChinazClient.JSON.readTree(
                                    new String(body, java.nio.charset.StandardCharsets.UTF_8));
                    JsonNode state = field(root, "StateCode");
                    if (state == null || !state.isIntegralNumber() || !state.canConvertToLong())
                        throw new IOException("Invalid site state code");
                    JsonNode result = field(root, "Result");
                    SiteTDK site = null;
                    if (result != null && !result.isNull()) {
                        if (!result.isObject()) throw new IOException("Invalid site result");
                        site =
                                new SiteTDK(
                                        input.domain,
                                        text(result, "Title"),
                                        text(result, "Keywords"),
                                        text(result, "Description"),
                                        text(result, "IP"));
                    }
                    if (!state.canConvertToInt()) return rejected(FailureKind.PROVIDER_REJECTION);
                    switch (state.intValue()) {
                        case 1:
                            if (site == null) throw new IOException("Missing site result");
                            if (Arrays.asList(
                                            site.domain,
                                            site.title,
                                            site.keywords,
                                            site.description,
                                            site.ipAddress)
                                    .stream()
                                    .anyMatch(value -> value.contains(key)))
                                return failed(
                                        "defect",
                                        FailureKind.AUTHENTICATION,
                                        "Provider returned the connection credential");
                            return QueryAttempt.branch("found", site, Receipt.empty());
                        case 10025:
                            return failed(
                                    "notFound",
                                    FailureKind.PROVIDER_REJECTION,
                                    "Site metadata unavailable");
                        case 10011:
                        case 10012:
                        case 10013:
                        case 10026:
                            return retry(FailureKind.RATE_LIMIT, delay);
                        case -1:
                        case 10020:
                        case 10024:
                        case 10029:
                        case 10034:
                            return retry(FailureKind.AVAILABILITY, delay);
                        case 10001:
                        case 10003:
                        case 10004:
                        case 10009:
                            return rejected(FailureKind.AUTHENTICATION);
                        case 10002:
                        case 10005:
                        case 10008:
                        case 10022:
                        case 10027:
                        case 10032:
                            return rejected(FailureKind.AUTHORIZATION);
                        default:
                            return rejected(FailureKind.PROVIDER_REJECTION);
                    }
                } catch (IOException malformed) {
                    return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid site metadata");
                }
            }
        } catch (ChinazClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "Site credential unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private static boolean validDomain(String domain) {
        if (domain == null
                || domain.length() < 3
                || domain.length() > 253
                || domain.indexOf('.') < 0) return false;
        for (String label : domain.split("\\.", -1))
            if (!LABEL.matcher(label).matches()) return false;
        return true;
    }

    private static JsonNode field(JsonNode object, String name) {
        if (object == null || !object.isObject()) return null;
        JsonNode value = null;
        for (Iterator<Map.Entry<String, JsonNode>> fields = object.fields(); fields.hasNext(); ) {
            Map.Entry<String, JsonNode> field = fields.next();
            if (name.equalsIgnoreCase(field.getKey())) value = field.getValue();
        }
        return value;
    }

    private static String text(JsonNode object, String name) throws IOException {
        JsonNode value = field(object, name);
        if (value == null || value.isNull()) return "";
        if (!value.isTextual()) throw new IOException("Invalid site metadata field");
        return value.textValue();
    }

    private static FailureKind rejectionKind(int status) {
        switch (status) {
            case 400:
            case 404:
                return FailureKind.VALIDATION;
            case 401:
                return FailureKind.AUTHENTICATION;
            case 403:
                return FailureKind.AUTHORIZATION;
            default:
                return FailureKind.PROVIDER_REJECTION;
        }
    }

    private static QueryAttempt<SiteTDK> rejected(FailureKind kind) {
        return failed("providerRejected", kind, "Provider rejected site query");
    }

    private static QueryAttempt<SiteTDK> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new SiteTDK("", "", "", "", ""),
                Receipt.empty(),
                new Failure(kind, "chinaz", "getSiteTDK", message));
    }

    private static QueryAttempt<SiteTDK> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "chinaz", "getSiteTDK", "Site metadata temporarily unavailable"),
                delay);
    }
}
