// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.yuandian;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class CompanyProfileQuery implements Query<GetCompanyProfileInput, GetCompanyProfileOutput> {
    private final YuandianClient client;
    private final QueryDefinition definition;

    CompanyProfileQuery(YuandianClient client) {
        this.client = client;
        definition = YuandianClient.definition("getCompanyProfile", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GetCompanyProfileOutput> invoke(Call call, GetCompanyProfileInput input)
            throws InterruptedException {
        if (input == null || !input.creditCode.matches("[0-9A-Z]{18}"))
            return failed("defect", FailureKind.VALIDATION, "Invalid company identifier");
        String path =
                "/open/rh_company_detail?"
                        + ProviderHttp.encodeQueryValues(
                                Collections.singletonMap(
                                        "tyshxydm", Collections.singletonList(input.creditCode)));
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
                        "Yuandian rejected the lookup");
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
                        YuandianClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
                long code = integer(wire, "code", false);
                String message = text(wire, "message");
                JsonNode data = field(wire, "data");
                GetCompanyProfileOutput output =
                        data.isNull() || data.isMissingNode()
                                ? null
                                : new GetCompanyProfileOutput(
                                        text(data, "企业ID"),
                                        text(data, "企业名称"),
                                        text(data, "经营状态"),
                                        text(data, "统一社会信用代码"),
                                        text(data, "行业"),
                                        text(data, "企业类型"));
                if (code == 429) return retry(FailureKind.RATE_LIMIT, delay);
                if (code >= 500) return retry(FailureKind.AVAILABILITY, delay);
                if (code != 200)
                    return failed(
                            "providerRejected",
                            code == 401
                                    ? FailureKind.AUTHENTICATION
                                    : code == 403
                                            ? FailureKind.AUTHORIZATION
                                            : FailureKind.PROVIDER_REJECTION,
                            "Provider rejected the company lookup");
                if (output == null && message.contains("未查询到"))
                    return failed("noData", FailureKind.NOT_FOUND, "No matching company");
                if (output == null
                        || output.name.isEmpty()
                        || size(output.name) > 255
                        || size(output.registrationStatus) > 100
                        || size(output.industry) > 255
                        || size(output.companyType) > 255
                        || output.companyID.isEmpty()
                        || size(output.companyID) > 255
                        || !output.creditCode.equals(input.creditCode))
                    throw new IllegalArgumentException();
                return QueryAttempt.branch("found", output, Receipt.empty(), null);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (YuandianClient.CredentialFailure invalid) {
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
                new GetCompanyProfileOutput("", "", "", "", "", ""),
                Receipt.empty(),
                new Failure(kind, "yuandian", "getCompanyProfile", message));
    }

    private QueryAttempt<GetCompanyProfileOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "yuandian", "getCompanyProfile", "Yuandian request failed"),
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
