// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.OperationRef;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Objects;
import org.junit.jupiter.api.Test;

class ConfluenceCredentialsTest {
    @Test void refreshesAndPersistsTheRotatedPairBeforeReading() throws Exception {
        JsonNode grant;
        try (InputStream cases = getClass().getResourceAsStream("/refresh-agreement-cases.json")) {
            grant = ConfluenceClient.JSON.readTree(Objects.requireNonNull(cases)).get(0);
        }
        String cloud = ConnectorConformanceTest.CLOUD;
        String endpoint = "https://api.atlassian.com";
        String access = grant.required("updates").required("access_token").asText();
        ConfluenceTestProject project = new ConfluenceTestProject(endpoint, cloud,
                (ObjectNode) grant.required("credentials"), Instant.now().minus(Duration.ofHours(1)));
        LoadedProject loaded = project.open();
        List<String> exchanges = new ArrayList<>();
        ConfluenceClient client = new ConfluenceClient(endpoint, cloud, 0,
                ConfluenceCredentials.fromProject(loaded, "confluence"), request -> {
                    exchanges.add(request.getMethod());
                    if (request.getUrl().equals(grant.required("endpoint").asText())) {
                        assertEquals(grant.required("parameters"), ConfluenceClient.JSON.readTree(request.getBody()));
                        assertEquals(Duration.ofSeconds(15), request.getTimeout());
                        return buffered(200, grant.required("response").toString());
                    }
                    assertEquals("Bearer " + access, request.getHeaders().get("Authorization"));
                    assertTrue(request.getUrl().startsWith(endpoint + "/ex/confluence/" + cloud));
                    return buffered(200, "{\"results\":[]}");
                });
        assertEquals("searched", client.searchPages().invoke(call(), search()).getBranch());
        assertEquals(Arrays.asList("POST", "GET"), exchanges);
        ObjectNode rotated = loaded.getConnections().readCredentialMaterial(ConfluenceTestProject.KEY)
                .getMaterial().getCredentials();
        grant.required("updates").fields().forEachRemaining(field ->
                assertEquals(field.getValue(), rotated.get(field.getKey())));
    }

    @Test void retainsUnexpiredCredentialsOn401AndRejectsReflectedSecrets() throws Exception {
        String secret = "fixture-refresh";
        String cloud = ConnectorConformanceTest.CLOUD;
        String endpoint = "https://api.atlassian.com";
        ObjectNode keys = ConfluenceClient.JSON.createObjectNode()
                .put("oauth_client_id", "fixture-client").put("oauth_client_secret", "fixture-secret")
                .put("access_token", "fixture-access").put("refresh_token", secret);
        LoadedProject project = new ConfluenceTestProject(endpoint, cloud, keys,
                Instant.now().plus(Duration.ofHours(1))).open();
        List<String> exchanges = new ArrayList<>();
        ConfluenceClient client = new ConfluenceClient(endpoint, cloud, 0,
                ConfluenceCredentials.fromProject(project, "confluence"), request -> {
                    exchanges.add(request.getMethod());
                    if (exchanges.size() == 1) return buffered(401, "{}");
                    return buffered(200, "{\"results\":[],\"echo\":\"fixture-\\u0072efresh\"}");
                });
        QueryAttempt<SearchPagesOutput> refused = client.searchPages().invoke(call(), search());
        assertEquals("providerRejected", refused.getBranch());
        assertEquals(FailureKind.AUTHENTICATION, refused.getFailure().getKind());
        assertEquals("invalidResponse", client.searchPages().invoke(call(), search()).getBranch());
        assertEquals(Arrays.asList("GET", "GET"), exchanges);
        ObjectNode retained = project.getConnections().readCredentialMaterial(ConfluenceTestProject.KEY)
                .getMaterial().getCredentials();
        assertEquals(keys, retained);
    }

    private static Call call() {
        return Call.create(CallId.of("337ce5ab-5af4-5790-98f8-9def5ed59b32"),
                new ConnectionRef("atlassian", "confluence"), new OperationRef("confluence", "searchPages"), null, 1);
    }

    private static SearchPagesInput search() {
        return new SearchPagesInput(null, 0, "");
    }

    private static ProviderHttpResponse buffered(int status, String body) {
        return ProviderHttpResponse.buffered(status, ProviderHttpHeaders.EMPTY,
                body.getBytes(StandardCharsets.UTF_8));
    }
}
