// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/chargebee/scenarios.json",
                "https://fixture.chargebee.com",
                "chargebee",
                new HashSet<>(
                        Arrays.asList(
                                "getSubscription",
                                "listSubscriptions",
                                "getCustomer",
                                "listCustomers",
                                "getInvoice",
                                "listInvoices",
                                "getEvent",
                                "listEvents")),
                "sample-chargebee-api-token",
                "",
                "");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        ChargebeeClient client =
                new ChargebeeClient(
                        credentials,
                        "https://fixture.chargebee.com",
                        transport,
                        scenario.required("name").asText().endsWith("-smallLimit") ? 16 : limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getSubscription":
                return client.getSubscription()
                        .invoke(
                                call,
                                ChargebeeClient.JSON.treeToValue(
                                        input, GetSubscriptionInput.class));
            case "listSubscriptions":
                return client.listSubscriptions()
                        .invoke(
                                call,
                                ChargebeeClient.JSON.treeToValue(
                                        input, ListSubscriptionsInput.class));
            case "getCustomer":
                return client.getCustomer()
                        .invoke(
                                call,
                                ChargebeeClient.JSON.treeToValue(input, GetCustomerInput.class));
            case "listCustomers":
                return client.listCustomers()
                        .invoke(
                                call,
                                ChargebeeClient.JSON.treeToValue(input, ListCustomersInput.class));
            case "getInvoice":
                return client.getInvoice()
                        .invoke(
                                call,
                                ChargebeeClient.JSON.treeToValue(input, GetInvoiceInput.class));
            case "listInvoices":
                return client.listInvoices()
                        .invoke(
                                call,
                                ChargebeeClient.JSON.treeToValue(input, ListInvoicesInput.class));
            case "getEvent":
                return client.getEvent()
                        .invoke(call, ChargebeeClient.JSON.treeToValue(input, GetEventInput.class));
            case "listEvents":
                return client.listEvents()
                        .invoke(
                                call,
                                ChargebeeClient.JSON.treeToValue(input, ListEventsInput.class));
            default:
                throw new AssertionError("Unknown Chargebee operation");
        }
    }

    @org.junit.jupiter.api.Test
    void rejectsUnusableBasicUsernamesBeforeDispatch() throws Exception {
        Call call =
                Call.create(
                        CallId.of("34c569b2-7283-4bf6-8a20-1fc521990b97"),
                        new ConnectionRef("chargebee", "chargebee"),
                        new OperationRef("chargebee", "getCustomer"),
                        null,
                        1);
        for (String key : Arrays.asList("", "example:username", "example\nusername")) {
            ChargebeeClient client =
                    new ChargebeeClient(
                            ignored -> new SecretString(key),
                            "https://fixture.chargebee.com",
                            request -> {
                                throw new AssertionError("unexpected provider request");
                            },
                            1048576);
            QueryAttempt<CustomerIdentity> attempt =
                    client.getCustomer().invoke(call, new GetCustomerInput("customer_1"));
            org.junit.jupiter.api.Assertions.assertEquals("defect", attempt.getBranch());
            org.junit.jupiter.api.Assertions.assertEquals(
                    FailureKind.AUTHENTICATION, attempt.getFailure().getKind());
        }
    }
}
