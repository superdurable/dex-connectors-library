// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.time.Duration;
import java.util.*;
import java.util.function.IntSupplier;

class ConnectorConformanceTest extends QueryScenarios {
    private static final String ORIGIN = "https://fixture.mixpanel.com";

    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/mixpanel/scenarios.json",
                ORIGIN,
                "mixpanel",
                new HashSet<>(
                        Arrays.asList(
                                "exportEvents", "trackEvent", "queryProfiles", "listSavedCohorts")),
                "service-user",
                "",
                "");
    }

    private MixpanelClient client(
            CredentialProvider<SecretString> credential,
            ProviderHttpTransport transport,
            int limit) {
        return new MixpanelClient(
                new MixpanelClient.Config(
                        12345,
                        ORIGIN,
                        ORIGIN + "/api/2.0",
                        ORIGIN + "/api/query",
                        Duration.ZERO,
                        limit),
                call ->
                        new MixpanelClient.Credentials(
                                credential.resolve(call), new SecretString("service-secret")),
                transport);
    }

    @Override
    protected boolean replayMutation(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            IntSupplier attempted,
            IntSupplier sent)
            throws Exception {
        if (!scenario.required("operation").asText().equals("trackEvent")) return false;
        MutationScenarios.replay(
                client(credentials, transport, 1 << 21).trackEvent(),
                call,
                MixpanelClient.JSON.treeToValue(scenario.required("input"), TrackEventInput.class),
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
        MixpanelClient client = client(credentials, transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "exportEvents":
                return client.exportEvents()
                        .invoke(
                                call,
                                MixpanelClient.JSON.treeToValue(input, ExportEventsInput.class));
            case "queryProfiles":
                return client.queryProfiles()
                        .invoke(
                                call,
                                MixpanelClient.JSON.treeToValue(input, QueryProfilesInput.class));
            case "listSavedCohorts":
                return client.listSavedCohorts()
                        .invoke(
                                call,
                                MixpanelClient.JSON.treeToValue(
                                        input, ListSavedCohortsInput.class));
            default:
                throw new AssertionError("Unknown Mixpanel query");
        }
    }
}
