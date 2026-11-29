// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.baishancloud;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class DescribeDomainQuery implements Query<DescribeDomainInput, DomainDetail> {
    private final BaishanCloudClient client;
    private static final DomainDetail EMPTY = new DomainDetail("", "", "", "", "");
    private final QueryDefinition definition =
            BaishanCloudClient.definition("describeDomain", QueryDefinition.class);

    DescribeDomainQuery(BaishanCloudClient client) {
        this.client = client;
        definition.validate();
    }

    public final QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<DomainDetail> invoke(Call call, DescribeDomainInput input)
            throws InterruptedException {
        String domain =
                input == null || input.domain == null
                        ? ""
                        : input.domain.replaceAll("(?U)^\\s+|\\s+$", "").toLowerCase(Locale.ROOT);
        if (domain.length() > 253
                || !domain.matches(
                        "[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+"))
            return failed("defect", FailureKind.VALIDATION, "BaishanCloud domain name is invalid");
        try {
            SecretString credentials = client.resolveCredentials(call);
            try (ProviderHttpResponse response = client.send(credentials, domain)) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                if (delay.isZero())
                    delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("X-Retry-After"), Instant.now());
                if (status == 429 || status == 408 || status >= 500) {
                    return status == 429
                            ? retry(
                                    FailureKind.RATE_LIMIT,
                                    "BaishanCloud rate limited the request",
                                    delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "BaishanCloud is temporarily unavailable",
                                    delay);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "BaishanCloud response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "BaishanCloud response was interrupted",
                            Duration.ZERO);
                }
                if (status != 200) {
                    FailureKind kind;
                    switch (status) {
                        case 401:
                            kind = FailureKind.AUTHENTICATION;
                            break;
                        case 403:
                            kind = FailureKind.AUTHORIZATION;
                            break;
                        case 400:
                        case 404:
                            kind = FailureKind.VALIDATION;
                            break;
                        default:
                            kind = FailureKind.PROVIDER_REJECTION;
                    }
                    return failed(
                            "providerRejected",
                            kind,
                            "BaishanCloud rejected the query with HTTP " + status);
                }
                try {
                    JsonNode root =
                            BaishanCloudClient.JSON.readTree(
                                    new String(body, java.nio.charset.StandardCharsets.UTF_8));
                    if (root == null || !root.isObject())
                        throw new IOException("Missing BaishanCloud fields");
                    return decode(root, domain);
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "BaishanCloud returned an invalid domain response");
                }
            }
        } catch (BaishanCloudClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(
                    FailureKind.AVAILABILITY, "BaishanCloud domain request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<DomainDetail> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "baishancloud", "describeDomain", message));
    }

    private QueryAttempt<DomainDetail> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "baishancloud", "describeDomain", message), delay);
    }

    private QueryAttempt<DomainDetail> decode(JsonNode root, String domain) throws IOException {
        JsonNode code = field(root, "code");
        if (code == null || !code.isIntegralNumber() || !code.canConvertToLong())
            throw new IOException("Invalid code");
        JsonNode rows = field(root, "data");
        List<DomainDetail> details = new ArrayList<>();
        if (rows != null && !rows.isNull()) {
            if (!rows.isArray()) throw new IOException("Invalid domain list");
            for (JsonNode row : rows) {
                if (!row.isObject() && !row.isNull())
                    throw new IOException("Invalid domain detail");
                details.add(
                        new DomainDetail(
                                text(field(row, "id")),
                                text(field(row, "domain")),
                                text(field(row, "type")),
                                text(field(row, "status")),
                                text(field(row, "cname"))));
            }
        }
        if (code.longValue() != 0)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "BaishanCloud rejected the query with code " + code.longValue());
        if (rows == null || rows.isNull() || details.size() > 1)
            throw new IOException("Invalid domain list");
        if (details.isEmpty())
            return failed("notFound", FailureKind.NOT_FOUND, "BaishanCloud domain was not found");
        DomainDetail value = details.get(0);
        if (value.id.isEmpty()
                || !value.domain.equalsIgnoreCase(domain)
                || value.type.isEmpty()
                || value.status.isEmpty()
                || value.cname.isEmpty()) throw new IOException("Invalid domain detail");
        return QueryAttempt.branch("found", value, Receipt.empty());
    }

    private static String text(JsonNode value) throws IOException {
        if (value == null || value.isNull()) return "";
        if (!value.isTextual()) throw new IOException("Invalid domain detail field");
        return value.textValue();
    }

    private static JsonNode field(JsonNode fields, String name) {
        JsonNode value = null;
        Iterator<Map.Entry<String, JsonNode>> entries = fields.fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> entry = entries.next();
            if (entry.getKey().equalsIgnoreCase(name)) value = entry.getValue();
        }
        return value;
    }
}
