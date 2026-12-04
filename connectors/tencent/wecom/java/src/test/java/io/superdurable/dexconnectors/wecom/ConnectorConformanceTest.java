// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.MutationScenarios;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    private static final Set<String> OPERATIONS = declaredOperations();

    private static Set<String> declaredOperations() {
        Set<String> ids = new HashSet<>();
        try (java.io.InputStream resource =
                ConnectorConformanceTest.class.getResourceAsStream(
                        "/META-INF/dex-connectors/tencent/wecom/dex-connector.json")) {
            for (JsonNode factory :
                    WeComClient.JSON
                            .readTree(Objects.requireNonNull(resource))
                            .required("factories"))
                ids.add(factory.required("operationId").asText());
            return Collections.unmodifiableSet(ids);
        } catch (java.io.IOException error) {
            throw new IllegalStateException("Invalid WeCom package metadata", error);
        }
    }

    ConnectorConformanceTest() {
        super(
                "../../../../conformance/connectors/tencent/wecom/scenarios.json",
                "https://qyapi.weixin.qq.com",
                "wecom",
                OPERATIONS,
                "REDACTED-WEBHOOK-KEY",
                "",
                "");
    }

    @Override
    protected boolean includesOperation(String operation) {
        return OPERATIONS.contains(operation);
    }

    @Override
    protected boolean replayMutation(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            java.util.function.IntSupplier attempted,
            java.util.function.IntSupplier sent)
            throws Exception {
        if ("sendApplicationMessage".equals(scenario.required("operation").asText())) {
            WeComClient client =
                    new WeComClient(
                            c ->
                                    WeComCredentials.application(
                                            "ww1a2b3c4d5e6f7a8b",
                                            "1000002",
                                            new SecretString("REDACTED_CORP_SECRET")),
                            "https://qyapi.weixin.qq.com",
                            transport,
                            262144);
            MutationScenarios.replay(
                    client.sendApplicationMessage(),
                    call,
                    WeComClient.JSON.treeToValue(
                            scenario.required("input"), SendApplicationMessageInput.class),
                    scenario,
                    attempted,
                    sent);
            return true;
        }
        if (!"sendGroupRobotMessage".equals(scenario.required("operation").asText())) return false;
        WeComClient client =
                new WeComClient(
                        c -> WeComCredentials.groupRobot(new SecretString("REDACTED-WEBHOOK-KEY")),
                        "https://qyapi.weixin.qq.com",
                        transport,
                        262144);
        MutationScenarios.replay(
                client.sendGroupRobotMessage(),
                call,
                WeComClient.JSON.treeToValue(
                        scenario.required("input"), SendGroupRobotMessageInput.class),
                scenario,
                attempted,
                sent);
        return true;
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        throw new AssertionError("Unknown WeCom operation");
    }
}
