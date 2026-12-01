// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.projectconfig.Configuration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConfigurationStore;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionConfiguration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionStore;
import io.superdurable.dexconnectors.sdk.projectconfig.CredentialMaterial;
import io.superdurable.dexconnectors.sdk.projectconfig.InMemoryObjectStore;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.projectconfig.ProjectConfigurationLoader;
import io.superdurable.dexconnectors.sdk.projectconfig.Scope;
import java.io.IOException;
import java.time.Instant;

final class ZohoProjectFixture {
    static final ConnectionKey KEY = new ConnectionKey("zoho-crm", ZohoExampleOperations.CONNECTION_NAME);

    private ZohoProjectFixture() {}

    static LoadedProject project(String method, String apiDomain) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("zoho-crm-fixture", "preview");
        ObjectNode credentials = RecordResults.JSON.createObjectNode()
                .put("oauth_client_id", "synthetic-client")
                .put("oauth_client_secret", "synthetic-secret")
                .put("access_token", "synthetic-access")
                .put("refresh_token", "synthetic-refresh")
                .put("api_domain", apiDomain);
        new ConnectionStore(objects, scope).replaceCredential(KEY, 0, new CredentialMaterial(
                credentials, Rfc3339NanoTimestamp.fromInstant(Instant.now().plusSeconds(3_600)), method));
        ConfigurationStore store = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry = new ConnectionConfiguration("zoho-crm", ZohoExampleOperations.CONNECTION_NAME,
                "github.com/superdurable/dex-connectors-library/connectors/zoho/crm/go", "zoho",
                RecordResults.JSON.createObjectNode(), method, "");
        Configuration installed = store.writeConfiguration(0,
                Configuration.newBuilder(scope, 1).addConnection(entry).build()).getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, store.freezeConfiguration(installed.getRevision()), null);
    }
}
