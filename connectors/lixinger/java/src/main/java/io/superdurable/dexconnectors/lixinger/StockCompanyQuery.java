// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lixinger;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class StockCompanyQuery implements Query<ListStockCompaniesInput, ListStockCompaniesOutput> {
    private final LixingerClient client;
    private final QueryDefinition definition;

    StockCompanyQuery(LixingerClient client) {
        this.client = client;
        definition = LixingerClient.definition("listStockCompanies", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<ListStockCompaniesOutput> invoke(Call call, ListStockCompaniesInput input)
            throws InterruptedException {
        if (input == null || input.stockCodes.isEmpty() || input.stockCodes.size() > 100)
            return failed(
                    "defect", FailureKind.VALIDATION, "Select one to one hundred stock codes");
        Set<String> requested = new HashSet<>();
        for (String stockCode : input.stockCodes) {
            if (stockCode == null || !stockCode.matches("[0-9]{6}") || !requested.add(stockCode))
                return failed(
                        "defect",
                        FailureKind.VALIDATION,
                        "Stock codes must be distinct six-digit identifiers");
        }
        String token;
        try {
            token = client.token(call);
        } catch (LixingerClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "Lixinger API key unavailable");
        }
        try (ProviderHttpResponse response = client.lookup(input, token)) {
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
            if (status != 200)
                return failed(
                        "providerRejected",
                        status == 403
                                ? FailureKind.AUTHORIZATION
                                : status == 401
                                        ? FailureKind.AUTHENTICATION
                                        : FailureKind.PROVIDER_REJECTION,
                        "Lixinger rejected the lookup");
            try {
                JsonNode wire =
                        LixingerClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                return classify(wire, requested, token);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<ListStockCompaniesOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListStockCompaniesOutput(Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "lixinger", "listStockCompanies", message));
    }

    private QueryAttempt<ListStockCompaniesOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "lixinger", "listStockCompanies", "Lixinger request failed"),
                delay);
    }

    private QueryAttempt<ListStockCompaniesOutput> classify(
            JsonNode wire, Set<String> requested, String token) {
        JsonNode code = field(wire, "code");
        if (!code.isIntegralNumber() || !code.canConvertToLong())
            throw new IllegalArgumentException();
        JsonNode rows = field(wire, "data");
        if (!rows.isMissingNode() && !rows.isNull() && !rows.isArray())
            throw new IllegalArgumentException();
        List<StockCompany> companies = new ArrayList<>();
        if (rows.isArray())
            for (JsonNode row : rows) {
                if (row.isNull()) companies.add(new StockCompany("", "", "", ""));
                else
                    companies.add(
                            new StockCompany(
                                    text(row, "stockCode"),
                                    text(row, "name"),
                                    text(row, "exchange"),
                                    text(row, "listingStatus")));
            }
        if (code.longValue() != 1)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Lixinger rejected the company lookup");
        if (!rows.isArray() || companies.size() > requested.size())
            throw new IllegalArgumentException();
        for (StockCompany company : companies) {
            if (!requested.remove(company.stockCode)
                    || company.name.isEmpty()
                    || company.name.getBytes(StandardCharsets.UTF_8).length > 512
                    || !(company.exchange.equals("sh")
                            || company.exchange.equals("sz")
                            || company.exchange.equals("bj"))
                    || company.listingStatus.getBytes(StandardCharsets.UTF_8).length > 128)
                throw new IllegalArgumentException();
            if (company.name.contains(token)
                    || company.listingStatus.contains(token)
                    || company.stockCode.contains(token)
                    || company.exchange.contains(token))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Lixinger returned the connection credential");
        }
        return QueryAttempt.branch(
                "listed", new ListStockCompaniesOutput(companies), Receipt.empty());
    }

    private static String text(JsonNode row, String name) {
        JsonNode value = field(row, name);
        if (value.isMissingNode() || value.isNull()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException();
        return value.textValue();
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
}
