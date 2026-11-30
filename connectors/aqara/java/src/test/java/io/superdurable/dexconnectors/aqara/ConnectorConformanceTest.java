// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.aqara;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/aqara/scenarios.json",
                "https://open-cn.aqara.com",
                "aqara",
                "listDevices",
                "access-token",
                "",
                "listDevices-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> keys,
            ProviderHttpTransport http,
            int limit)
            throws Exception {
        DeviceList.ListDevicesOperation operation =
                new DeviceList.ListDevicesOperation(
                        "https://open-cn.aqara.com",
                        c ->
                                new DeviceList.Credentials(
                                        "app-id",
                                        "key-id",
                                        new SecretString("app-key"),
                                        keys.resolve(c)),
                        http,
                        scenario.path("name").asText().endsWith("-oversized") ? 4 : limit,
                        () ->
                                new byte[] {
                                    0x31,
                                    0x56,
                                    (byte) 0x85,
                                    0x32,
                                    (byte) 0x99,
                                    (byte) 0xf3,
                                    0x13,
                                    (byte) 0xe2,
                                    0x3d,
                                    (byte) 0xc1,
                                    0x2e,
                                    0x17,
                                    0x03,
                                    (byte) 0xdc,
                                    0x12,
                                    (byte) 0xe1
                                },
                        () -> 1698315752000L);
        return operation.invoke(
                call, DeviceList.JSON.treeToValue(scenario.get("input"), ListDevicesInput.class));
    }
}
