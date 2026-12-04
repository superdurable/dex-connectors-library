// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.greenhouse;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import java.io.IOException;

final class GreenhouseTestProject {
    static LoadedProject exampleProject(String id, String secret) throws IOException {
        if (id.isEmpty() || secret.isEmpty())
            throw new IllegalArgumentException("Greenhouse integration credentials are required");
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("greenhouse-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("client_id", id)
                        .put("client_secret", secret)
                        .put("access_token", "expired");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("greenhouse", "greenhouse"),
                0,
                new CredentialMaterial(
                        credentials,
                        io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp.fromWire(
                                "2000-01-01T00:00:00Z"),
                        "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "greenhouse",
                        "greenhouse",
                        "github.com/superdurable/dex-connectors-library/connectors/greenhouse/go",
                        "greenhouse",
                        json.createObjectNode().put("baseUrl", "https://harvest.greenhouse.io/v3"));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
