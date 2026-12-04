// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tianyancha;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class CompanyProfileQuery implements Query<GetCompanyProfileInput, GetCompanyProfileOutput> {
    private final TianyanchaClient client;
    private final QueryDefinition definition;

    CompanyProfileQuery(TianyanchaClient client) {
        this.client = client;
        definition = TianyanchaClient.definition("getCompanyProfile", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GetCompanyProfileOutput> invoke(Call call, GetCompanyProfileInput input)
            throws InterruptedException {
        if (input == null
                || input.keyword.isEmpty()
                || input.keyword.matches("(?s).*[\\r\\n\\x00].*")
                || !input.keyword.equals(input.keyword.replaceAll("(?U)^\\s+|\\s+$", ""))
                || size(input.keyword) > 255)
            return failed("defect", FailureKind.VALIDATION, "Invalid company identifier");
        String path =
                "/services/v4/open/baseinfoV3?"
                        + ProviderHttp.encodeQueryValues(
                                Collections.singletonMap(
                                        "keyword", Collections.singletonList(input.keyword)));
        try (ProviderHttpResponse response = client.send(call, path)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status != 200)
                return failed(
                        "providerRejected",
                        status == 403
                                ? FailureKind.AUTHORIZATION
                                : status == 401
                                        ? FailureKind.AUTHENTICATION
                                        : FailureKind.PROVIDER_REJECTION,
                        "Tianyancha rejected the lookup");
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Response exceeded configured limit");
            }
            try {
                JsonNode wire =
                        TianyanchaClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
                long code = integer(wire, "error_code", false);
                JsonNode data = field(wire, "result");
                GetCompanyProfileOutput output =
                        data.isNull() || data.isMissingNode()
                                ? null
                                : new GetCompanyProfileOutput(
                                        integer(data, "id", true),
                                        text(data, "name"),
                                        text(data, "regStatus"),
                                        text(data, "creditCode"),
                                        text(data, "industry"),
                                        text(data, "regCapital"),
                                        text(data, "companyOrgType"));
                if (code == 300000)
                    return failed("noData", FailureKind.NOT_FOUND, "No matching company");
                if (code == 300004) return retry(FailureKind.RATE_LIMIT, delay);
                if (code == 300001 || code == 300012) return retry(FailureKind.AVAILABILITY, delay);
                if (code != 0) {
                    FailureKind kind = FailureKind.PROVIDER_REJECTION;
                    if (code == 300002 || code == 300003 || code == 300009)
                        kind = FailureKind.AUTHENTICATION;
                    if (code == 300005 || code == 300011) kind = FailureKind.AUTHORIZATION;
                    return failed("providerRejected", kind, "Provider rejected the company lookup");
                }
                if (output == null
                        || output.name.isEmpty()
                        || size(output.name) > 255
                        || size(output.registrationStatus) > 100
                        || size(output.industry) > 255
                        || size(output.companyType) > 255
                        || output.companyID <= 0
                        || size(output.creditCode) > 100
                        || size(output.registeredCapital) > 100)
                    throw new IllegalArgumentException();
                return QueryAttempt.branch("found", output, Receipt.empty(), null);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (TianyanchaClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<GetCompanyProfileOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GetCompanyProfileOutput(0, "", "", "", "", "", ""),
                Receipt.empty(),
                new Failure(kind, "tianyancha", "getCompanyProfile", message));
    }

    private QueryAttempt<GetCompanyProfileOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "tianyancha", "getCompanyProfile", "Tianyancha request failed"),
                delay);
    }

    private static int size(String text) {
        return text.getBytes(StandardCharsets.UTF_8).length;
    }

    private static long integer(JsonNode wire, String key, boolean optional) {
        JsonNode value = field(wire, key);
        if (optional && (value.isMissingNode() || value.isNull())) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException();
        return value.longValue();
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
