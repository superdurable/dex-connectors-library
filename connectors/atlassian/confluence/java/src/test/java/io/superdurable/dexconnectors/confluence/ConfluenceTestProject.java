// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import java.io.IOException;
import java.time.Instant;

final class ConfluenceTestProject {
    private static final String MODULE =
            "github.com/superdurable/dex-connectors-library/connectors/atlassian/confluence/go";
    static final ConnectionKey KEY = new ConnectionKey("confluence", "confluence");
    private final InMemoryObjectStore storage = new InMemoryObjectStore();
    private final Scope scope = new Scope("confluence-example", "preview");
    private final SnapshotRef snapshot;

    ConfluenceTestProject(String endpoint, String cloudId, ObjectNode credentials, Instant expiry)
            throws IOException {
        this(endpoint, cloudId, credentials, expiry, 0, null);
    }

    ConfluenceTestProject(String endpoint, String cloudId, ObjectNode credentials, Instant expiry,
            long pollInterval, ObjectNode triggerBinding) throws IOException {
        ObjectNode settings = ConfluenceClient.JSON.createObjectNode().put("endpoint", endpoint);
        if (!cloudId.isEmpty()) settings.put("cloudId", cloudId);
        if (pollInterval != 0) settings.put("pollInterval", pollInterval);
        ConnectionConfiguration connection =
                new ConnectionConfiguration("confluence", "confluence", MODULE, "atlassian", settings);
        ConfigurationStore configurations = new ConfigurationStore(storage, scope);
        Configuration.Builder configuration = Configuration.newBuilder(scope, 1).addConnection(connection);
        if (triggerBinding != null) configuration.addTriggerBinding(triggerBinding);
        Configuration saved = configurations.writeConfiguration(0, configuration.build()).getConfiguration();
        snapshot = configurations.freezeConfiguration(saved.getRevision());
        new ConnectionStore(storage, scope).replaceCredential(KEY, 0,
                new CredentialMaterial(credentials, Rfc3339NanoTimestamp.fromInstant(expiry), "oauth2"));
    }

    LoadedProject open() throws IOException {
        return ProjectConfigurationLoader.loadProjectFromObjectStore(storage, scope, snapshot, null);
    }
}
