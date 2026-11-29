// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zhihuiya;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class GetPatentValuationQuery
        implements Query<GetPatentValuationInput, GetPatentValuationOutput> {
    private final ZhihuiyaClient client;
    private static final GetPatentValuationOutput EMPTY =
            new GetPatentValuationOutput("", "", 0, 0, 0, 0, 0, 0);
    private final QueryDefinition definition =
            ZhihuiyaClient.definition("getPatentValuation", QueryDefinition.class);

    GetPatentValuationQuery(ZhihuiyaClient client) {
        this.client = client;
        definition.validate();
    }

    public final QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<GetPatentValuationOutput> invoke(Call call, GetPatentValuationInput input)
            throws InterruptedException {
        if (input == null
                || input.publicationNumber == null
                || !input.publicationNumber.matches("[A-Z]{2}[A-Z0-9]{5,24}"))
            return failed(
                    "defect",
                    FailureKind.VALIDATION,
                    "Zhihuiya requires a valid patent publication number");
        try {
            SecretString credentials = client.resolveCredentials(call);
            try (ProviderHttpResponse response =
                    client.send(credentials, input.publicationNumber)) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                if (status == 429 || status == 408 || status >= 500) {
                    return status == 429
                            ? retry(
                                    FailureKind.RATE_LIMIT,
                                    "Zhihuiya rate limited the request",
                                    delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "Zhihuiya valuation service is temporarily unavailable",
                                    delay);
                }
                switch (status) {
                    case 404:
                        return failed(
                                "noData",
                                FailureKind.NOT_FOUND,
                                "Zhihuiya did not find the valuation");
                    case 401:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHENTICATION,
                                "Zhihuiya rejected valuation request with HTTP 401");
                    case 403:
                        return failed(
                                "providerRejected",
                                FailureKind.AUTHORIZATION,
                                "Zhihuiya rejected valuation request with HTTP 403");
                    case 200:
                        break;
                    default:
                        return failed(
                                "providerRejected",
                                FailureKind.PROVIDER_REJECTION,
                                "Zhihuiya rejected valuation request with HTTP " + status);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Zhihuiya response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "Zhihuiya response was interrupted",
                            Duration.ZERO);
                }
                try {
                    JsonNode root =
                            ZhihuiyaClient.JSON.readTree(
                                    new String(body, java.nio.charset.StandardCharsets.UTF_8));
                    if (root == null || !root.isObject())
                        throw new IOException("Missing Zhihuiya fields");
                    return decode(root, input.publicationNumber, delay);
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "Zhihuiya returned invalid valuation data");
                }
            }
        } catch (ZhihuiyaClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(
                    FailureKind.AVAILABILITY, "Zhihuiya valuation request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<GetPatentValuationOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "zhihuiya", "getPatentValuation", message));
    }

    private QueryAttempt<GetPatentValuationOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "zhihuiya", "getPatentValuation", message), delay);
    }

    private QueryAttempt<GetPatentValuationOutput> decode(
            JsonNode root, String number, Duration delay) throws IOException {
        JsonNode status = field(root, "status");
        JsonNode codeField = field(root, "error_code");
        if (status == null || !status.isBoolean() || codeField == null || codeField.isNull())
            throw new IOException("Invalid valuation status");
        long code = integer(codeField);
        JsonNode rows = field(root, "data");
        List<GetPatentValuationOutput> values = new ArrayList<>();
        if (rows != null && !rows.isNull()) {
            if (!rows.isArray()) throw new IOException("Invalid patent list");
            for (JsonNode row : rows) values.add(readPatent(row));
        }
        if (!status.booleanValue() || code != 0) {
            if (code >= 67200000 && code <= 67200002)
                return retry(FailureKind.RATE_LIMIT, "Zhihuiya rate limited the request", delay);
            if (code == 68300005 || code == 68300008 || code == 67200100)
                return retry(FailureKind.AVAILABILITY, "Zhihuiya temporarily unavailable", delay);
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Zhihuiya rejected the valuation request");
        }
        if (values.isEmpty())
            return failed("noData", FailureKind.NOT_FOUND, "No matching valuation");
        GetPatentValuationOutput value = values.get(0);
        if (values.size() != 1
                || value == null
                || !value.publicationNumber.equals(number)
                || value.patentID.isEmpty()) throw new IOException("Unexpected patent valuation");
        return QueryAttempt.branch("found", value, Receipt.empty());
    }

    private static GetPatentValuationOutput readPatent(JsonNode row) throws IOException {
        if (row.isNull()) return null;
        if (!row.isObject()) throw new IOException("Invalid patent");
        String number = text(field(row, "pn"));
        String patent = text(field(row, "patent_id"));
        JsonNode scores = field(row, "patsnap_patent_valuation");
        if (scores == null || scores.isNull()) return null;
        if (!scores.isObject()) throw new IOException("Invalid patent scores");
        return new GetPatentValuationOutput(
                number,
                patent,
                integer(field(scores, "patent_value")),
                integer(field(scores, "patsnap_legal")),
                integer(field(scores, "patsnap_market")),
                integer(field(scores, "patsnap_economy")),
                integer(field(scores, "patsnap_strategic")),
                integer(field(scores, "patsnap_technology")));
    }

    private static long integer(JsonNode value) throws IOException {
        if (value == null || value.isNull()) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IOException("Invalid valuation integer");
        return value.longValue();
    }

    private static String text(JsonNode value) throws IOException {
        if (value == null || value.isNull()) return "";
        if (!value.isTextual()) throw new IOException("Invalid patent identifier");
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
