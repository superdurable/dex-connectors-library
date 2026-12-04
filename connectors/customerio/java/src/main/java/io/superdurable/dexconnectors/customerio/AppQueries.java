// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.Duration;
import java.util.*;

abstract class AppQueries<I, O> implements Query<I, O> {
    private final CustomerioClient client;
    private final String operation;
    private final String success;
    private final O empty;
    private final QueryDefinition definition;

    AppQueries(CustomerioClient client, String operation, String success, O empty) {
        this.client = client;
        this.operation = operation;
        this.success = success;
        this.empty = empty;
        definition = CustomerioClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    abstract String path(I input);

    abstract O decode(JsonNode page, I input);

    @Override
    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        if (input == null)
            return failed("defect", FailureKind.VALIDATION, "Missing Customerio input");
        String path;
        try {
            path = path(input);
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, "Invalid Customerio filters");
        }
        try (ProviderHttpResponse response = client.send(call, path)) {
            if (response.getStatusCode() != 200) return classify(response);
            byte[] body = response.readBoundedBody(client.byteLimit());
            try {
                return QueryAttempt.branch(
                        success,
                        decode(
                                CustomerioClient.JSON.readTree(
                                        new String(body, java.nio.charset.StandardCharsets.UTF_8)),
                                input),
                        Receipt.empty());
            } catch (IOException | IllegalArgumentException invalid) {
                return failed(
                        "invalidResponse", FailureKind.PROTOCOL, "Malformed Customerio response");
            }
        } catch (CustomerioClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "Customerio credential unavailable");
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Customerio response exceeded limit");
        } catch (IOException unavailable) {
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
    }

    private QueryAttempt<O> classify(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        if (status == 429)
            return retry(FailureKind.RATE_LIMIT, CustomerioClient.retryDelay(response));
        if (status == 408 || status >= 500)
            return retry(FailureKind.AVAILABILITY, CustomerioClient.retryDelay(response));
        if (status == 404
                && ("getCampaign".equals(operation) || "getCampaignMetrics".equals(operation)))
            return failed("notFound", FailureKind.NOT_FOUND, "Customer.io campaign was not found");
        return failed(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                "Customer.io rejected HTTP " + status);
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                empty,
                Receipt.empty(),
                new Failure(kind, "customerio", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(
                        kind,
                        "customerio",
                        operation,
                        "Customerio request temporarily unavailable"),
                delay);
    }

    static final class GetCustomersByEmail
            extends AppQueries<GetCustomersByEmailInput, CustomerLookupPage> {
        GetCustomersByEmail(CustomerioClient client) {
            super(client, "getCustomersByEmail", "found", new CustomerLookupPage("", null));
        }

        String path(GetCustomersByEmailInput input) {
            if (!AppResponses.validEmail(input.email))
                throw new IllegalArgumentException("Invalid email");
            try {
                return "/v1/customers?email=" + java.net.URLEncoder.encode(input.email, "UTF-8");
            } catch (UnsupportedEncodingException impossible) {
                throw new AssertionError(impossible);
            }
        }

        CustomerLookupPage decode(JsonNode page, GetCustomersByEmailInput input) {
            return AppResponses.customers(page, input.email);
        }
    }

    static final class GetCampaign extends AppQueries<GetCampaignInput, CampaignSummary> {
        GetCampaign(CustomerioClient client) {
            super(client, "getCampaign", "found", new CampaignSummary(0, "", false, ""));
        }

        String path(GetCampaignInput input) {
            if (input.campaignId <= 0) throw new IllegalArgumentException("Invalid campaign ID");
            return "/v1/campaigns/" + input.campaignId;
        }

        CampaignSummary decode(JsonNode page, GetCampaignInput input) {
            return AppResponses.campaign(AppResponses.field(page, "campaign"));
        }
    }

    static final class ListCampaigns extends AppQueries<ListCampaignsInput, CampaignsPage> {
        ListCampaigns(CustomerioClient client) {
            super(client, "listCampaigns", "listed", new CampaignsPage(null));
        }

        String path(ListCampaignsInput input) {
            return "/v1/campaigns";
        }

        CampaignsPage decode(JsonNode page, ListCampaignsInput input) {
            return AppResponses.campaigns(page);
        }
    }

    static final class GetCampaignMetrics
            extends AppQueries<GetCampaignMetricsInput, CampaignMetrics> {
        GetCampaignMetrics(CustomerioClient client) {
            super(client, "getCampaignMetrics", "found", new CampaignMetrics(0, null));
        }

        String path(GetCampaignMetricsInput input) {
            if (input.campaignId <= 0
                    || input.startUnix <= 0
                    || input.endUnix <= input.startUnix
                    || input.endUnix - input.startUnix > 10L * 366 * 86400
                    || !Arrays.asList("hours", "days", "weeks", "months")
                            .contains(input.resolution))
                throw new IllegalArgumentException("Invalid metrics window");
            return "/v1/campaigns/"
                    + input.campaignId
                    + "/metrics?end="
                    + input.endUnix
                    + "&res="
                    + input.resolution
                    + "&start="
                    + input.startUnix
                    + "&version=2";
        }

        CampaignMetrics decode(JsonNode page, GetCampaignMetricsInput input) {
            return AppResponses.metrics(page, input.campaignId);
        }
    }
}
