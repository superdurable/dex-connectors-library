// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chinaz;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/chinaz/scenarios.json",
                "https://fixture.chinaz.com",
                "chinaz",
                "getSiteTDK",
                "secretTestKey",
                "getSiteTDK-defect",
                "getSiteTDK-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        ChinazClient client =
                new ChinazClient(credentials, "https://fixture.chinaz.com", transport, limit);
        return client.getSiteTDK()
                .invoke(
                        call,
                        ChinazClient.JSON.treeToValue(
                                scenario.required("input"), GetSiteTDKInput.class));
    }

    @org.junit.jupiter.api.Test
    void verifiesBinaryMultipartFraming() throws Exception {
        com.fasterxml.jackson.databind.node.ObjectNode part = ChinazClient.JSON.createObjectNode();
        part.put("bodyBase64", "AP8=");
        part.putObject("headers").putArray("Content-Disposition").add("form-data; name=\"file\"");
        JsonNode parts = ChinazClient.JSON.createArrayNode().add(part);
        String opening = "--test\r\ncontent-disposition: form-data; name=\"file\"\r\n\r\n";
        String ending = "\r\n--test--\r\n";
        String type = "multipart/form-data; boundary=\"test\"";
        String wire = opening + "\u0000\u00ff" + ending;
        io.superdurable.dexconnectors.conformance.MultipartForm.assertParts(
                type, wire.getBytes(java.nio.charset.StandardCharsets.ISO_8859_1), parts);
        for (String damaged :
                java.util.Arrays.asList(
                        wire.replace("file", "domain"), opening + "ab" + ending, wire + "extra")) {
            org.junit.jupiter.api.Assertions.assertThrows(
                    AssertionError.class,
                    () ->
                            io.superdurable.dexconnectors.conformance.MultipartForm.assertParts(
                                    type,
                                    damaged.getBytes(java.nio.charset.StandardCharsets.ISO_8859_1),
                                    parts));
        }
    }
}
