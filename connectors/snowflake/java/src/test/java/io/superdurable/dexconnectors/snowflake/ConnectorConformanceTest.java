// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.MutationScenarios;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    private static final Set<String> OPERATIONS = declaredOperations();

    private static Set<String> declaredOperations() {
        Set<String> ids = new HashSet<>();
        try (java.io.InputStream resource =
                ConnectorConformanceTest.class.getResourceAsStream(
                        "/META-INF/dex-connectors/snowflake/dex-connector.json")) {
            for (JsonNode factory :
                    SnowflakeClient.JSON
                            .readTree(Objects.requireNonNull(resource))
                            .required("factories"))
                ids.add(factory.required("operationId").asText());
            return Collections.unmodifiableSet(ids);
        } catch (java.io.IOException error) {
            throw new IllegalStateException("Invalid Snowflake package metadata", error);
        }
    }

    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/snowflake/scenarios.json",
                "https://myorg-analytics.snowflakecomputing.com",
                "snowflake",
                OPERATIONS,
                "pat-secret-value-0123456789",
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
        if ("getStatementResult".equals(scenario.path("operation").asText())) return false;
        CredentialProvider<SnowflakeCredentials> source =
                c -> SnowflakeCredentials.programmaticAccessToken(credentials.resolve(c));
        ProviderHttpTransport http = transport;
        if ("submit-key-pair-jwt".equals(scenario.path("name").asText())) {
            KeyPairGenerator generator = KeyPairGenerator.getInstance("RSA");
            generator.initialize(2048);
            KeyPair pair = generator.generateKeyPair();
            SecretString pem =
                    new SecretString(
                            "-----BEGIN PRIVATE KEY-----\n"
                                    + Base64.getEncoder()
                                            .encodeToString(pair.getPrivate().getEncoded())
                                    + "\n-----END PRIVATE KEY-----");
            source = c -> SnowflakeCredentials.keyPair("dex_service", pem);
            http =
                    request -> {
                        String bearer = request.getHeaders().get("Authorization");
                        assertTrue(bearer.startsWith("Bearer "));
                        String[] parts = bearer.substring(7).split("\\.");
                        try {
                            Signature signature = Signature.getInstance("SHA256withRSA");
                            signature.initVerify(pair.getPublic());
                            signature.update(
                                    (parts[0] + "." + parts[1])
                                            .getBytes(StandardCharsets.US_ASCII));
                            assertTrue(signature.verify(Base64.getUrlDecoder().decode(parts[2])));
                        } catch (GeneralSecurityException invalid) {
                            throw new AssertionError(invalid);
                        }
                        JsonNode claims =
                                SnowflakeClient.JSON.readTree(
                                        Base64.getUrlDecoder().decode(parts[1]));
                        assertEquals(
                                "MYORG-ANALYTICS.DEX_SERVICE", claims.required("sub").asText());
                        ProviderHttpRequest.Builder verified =
                                ProviderHttpRequest.newBuilder(
                                        request.getMethod(), request.getUrl());
                        request.getHeaders()
                                .forEach(
                                        (key, value) ->
                                                verified.header(
                                                        key,
                                                        key.equals("Authorization")
                                                                ? "Bearer conformance-key-pair-jwt"
                                                                : value));
                        return transport.send(verified.body(request.getBody()).build());
                    };
        }
        SnowflakeClient client =
                new SnowflakeClient(
                        "myorg-analytics",
                        source,
                        http,
                        java.time.Clock.systemUTC(),
                        SnowflakeClient.JSON
                                .createObjectNode()
                                .put("database", "ANALYTICS")
                                .put("schema", "BILLING")
                                .put("warehouse", "REPORTING_WH")
                                .put("role", "DEX_REPORTING"));
        if ("submitStatement".equals(scenario.path("operation").asText())) {
            MutationScenarios.replay(
                    client.submitStatement(),
                    call,
                    SnowflakeClient.JSON.treeToValue(
                            scenario.required("input"), SubmitStatementInput.class),
                    scenario,
                    attempted,
                    sent);
            return true;
        }
        MutationScenarios.replay(
                client.cancelStatement(),
                call,
                SnowflakeClient.JSON.treeToValue(
                        scenario.required("input"), CancelStatementInput.class),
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
        SnowflakeClient client =
                new SnowflakeClient(
                        "myorg-analytics",
                        c -> SnowflakeCredentials.programmaticAccessToken(credentials.resolve(c)),
                        transport,
                        java.time.Clock.systemUTC(),
                        SnowflakeClient.JSON.createObjectNode().put("maxRows", 1));
        return client.getStatementResult()
                .invoke(
                        call,
                        SnowflakeClient.JSON.treeToValue(
                                scenario.required("input"), GetStatementResultInput.class));
    }
}
