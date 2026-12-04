// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gusto;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import java.io.IOException;

final class GustoTestProject {
    static LoadedProject exampleProject(String id, String secret) throws IOException {
        if (id.isEmpty() || secret.isEmpty())
            throw new IllegalArgumentException("Gusto integration credentials are required");
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("gusto-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("oauth_client_id", id)
                        .put("oauth_client_secret", secret)
                        .put("access_token", "expired")
                        .put("refresh_token", "test-refresh");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("gusto", "gusto"),
                0,
                new CredentialMaterial(
                        credentials,
                        io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp.fromWire(
                                "2000-01-01T00:00:00Z"),
                        "oauth2"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "gusto",
                        "gusto",
                        "github.com/superdurable/dex-connectors-library/connectors/gusto/go",
                        "gusto",
                        json.createObjectNode()
                                .put("baseUrl", "https://api.gusto.com")
                                .put("redirectUri", "https://dex.example/callback"));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
