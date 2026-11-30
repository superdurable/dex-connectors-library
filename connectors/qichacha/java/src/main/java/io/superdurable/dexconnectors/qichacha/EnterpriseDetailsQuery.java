// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qichacha;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class EnterpriseDetailsQuery
        implements Query<GetEnterpriseBasicDetailsInput, GetEnterpriseBasicDetailsOutput> {
    private final QichachaClient client;
    private final QueryDefinition definition;

    EnterpriseDetailsQuery(QichachaClient client) {
        this.client = client;
        definition = QichachaClient.definition("getEnterpriseBasicDetails", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GetEnterpriseBasicDetailsOutput> invoke(
            Call call, GetEnterpriseBasicDetailsInput input) throws InterruptedException {
        if (input == null
                || input.keyword.isEmpty()
                || bytes(input.keyword) > 1000
                || !input.keyword.equals(input.keyword.replaceAll("(?U)^\\s+|\\s+$", "")))
            return failed("defect", FailureKind.VALIDATION, "Invalid enterprise keyword");
        try {
            QichachaCredentials keys = client.signingCredentials(call);
            try (ProviderHttpResponse response = client.lookup(input.keyword, keys)) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
                if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException oversized) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Response exceeded configured limit");
                }
                if (status != 200) return rejected();
                try {
                    JsonNode wire =
                            QichachaClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                    String outcome = text(wire, "Status");
                    JsonNode result = field(wire, "Result");
                    GetEnterpriseBasicDetailsOutput output = null;
                    String entityType = "";
                    if (!result.isMissingNode() && !result.isNull()) {
                        output =
                                new GetEnterpriseBasicDetailsOutput(
                                        text(result, "Name"),
                                        text(result, "CreditCode"),
                                        text(result, "Status"));
                        entityType = text(result, "EntType");
                    }
                    if (outcome.isEmpty()) return invalidResponse();
                    if (!"200".equals(outcome)) return rejected();
                    if (output == null
                            || output.name.isEmpty()
                            || output.registrationStatus.isEmpty()
                            || bytes(output.name) > 1000
                            || bytes(output.registrationStatus) > 100
                            || bytes(output.creditCode) > 50) return invalidResponse();
                    if (!Arrays.asList("0", "1", "4", "7", "9", "10", "11").contains(entityType))
                        return rejected();
                    for (String value :
                            Arrays.asList(
                                    output.name, output.creditCode, output.registrationStatus))
                        if (value.contains(keys.appKey.reveal())
                                || value.contains(keys.secretKey.reveal()))
                            return invalidResponse();
                    return QueryAttempt.branch("fetched", output, Receipt.empty(), null);
                } catch (IOException | IllegalArgumentException malformed) {
                    return invalidResponse();
                }
            }
        } catch (QichachaClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<GetEnterpriseBasicDetailsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GetEnterpriseBasicDetailsOutput("", "", ""),
                Receipt.empty(),
                new Failure(kind, "qichacha", "getEnterpriseBasicDetails", message));
    }

    private QueryAttempt<GetEnterpriseBasicDetailsOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(
                        kind, "qichacha", "getEnterpriseBasicDetails", "Qichacha request failed"),
                delay);
    }

    private static int bytes(String value) {
        return value.getBytes(StandardCharsets.UTF_8).length;
    }

    private QueryAttempt<GetEnterpriseBasicDetailsOutput> invalidResponse() {
        return failed(
                "invalidResponse", FailureKind.PROTOCOL, "Invalid Qichacha enterprise record");
    }

    private QueryAttempt<GetEnterpriseBasicDetailsOutput> rejected() {
        return failed(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                "Qichacha rejected the enterprise lookup");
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
