// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fofa;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionConfiguration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.projectconfig.ProjectCredentialProvider;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressPolicy;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpClient;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import java.io.IOException;
import java.io.InputStream;
import java.time.Duration;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;

/** A FOFA connection. Its per-request API Key stays in project credential storage. */
public final class FofaClient {
    static final ObjectMapper JSON = new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    static final String ENDPOINT = "https://fofa.info/api/v1/search/all";
    private static final long DEFAULT_TIMEOUT_NANOS = 15_000_000_000L;
    private static final long DEFAULT_LIMIT = 1L << 20;
    final CredentialProvider<SecretString> credentials;
    final ProviderHttpTransport transport;
    final long bodyLimit;

    /**
     * Bind a credential source using FOFA's fixed HTTPS endpoint and a 15-second request timeout.
     *
     * @param credentials per-call API Key provider
     */
    public FofaClient(CredentialProvider<SecretString> credentials) {
        this(credentials, DEFAULT_LIMIT, new ProviderHttpClient(Duration.ofNanos(DEFAULT_TIMEOUT_NANOS),
                AddressPolicy.PUBLIC_HTTPS));
    }

    /**
     * Bind an injected transport. The request still names the fixed FOFA endpoint.
     *
     * @param credentials per-call API Key provider
     * @param maxResponseBytes limit of successful response bytes, zero selects 1 MiB
     * @param transport provider HTTP transport that disables redirects
     */
    public FofaClient(CredentialProvider<SecretString> credentials, long maxResponseBytes,
            ProviderHttpTransport transport) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes < 0 || maxResponseBytes > 16L << 20) {
            throw new IllegalArgumentException("Invalid FOFA response body limit");
        }
        this.bodyLimit = maxResponseBytes == 0 ? DEFAULT_LIMIT : maxResponseBytes;
    }

    /**
     * Open a configured FOFA connection.
     *
     * @param project loaded project with connection settings and credential storage
     * @param connectionName the FOFA connection name
     * @return the bound FOFA client
     */
    public static FofaClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected = project.getConfiguration().getConnections().stream()
                .filter(entry -> "fofa".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
                .findFirst().orElseThrow(() -> new IllegalArgumentException("FOFA connection is missing"));
        if (!"fofa".equals(selected.getProvider())) throw new IllegalArgumentException("FOFA connection provider differs");
        long timeout = DEFAULT_TIMEOUT_NANOS;
        long limit = DEFAULT_LIMIT;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "timeout":
                    long configured = nonnegative(value);
                    if (configured != 0) timeout = configured;
                    break;
                case "maxResponseBytes": limit = nonnegative(value); break;
                default: throw new IllegalArgumentException("Unknown FOFA configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> keys = new ProjectCredentialProvider<>(
                project.getConnections(), new ConnectionKey("fofa", connectionName), material -> {
                    if (material.size() != 1 || !material.path("apiKey").isTextual())
                        throw new IllegalArgumentException("Invalid FOFA credential fields");
                    return new SecretString(material.get("apiKey").textValue());
                }, null);
        return new FofaClient(keys, limit, new ProviderHttpClient(Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS));
    }

    /**
     * Bind the exact-domain query. Provider requests may consume F-points.
     *
     * @return the search operation for Dex Execute
     */
    public Query<SearchDomainAssetsInput, SearchDomainAssetsOutput> searchDomainAssets() {
        return new FofaSearch(this);
    }

    static QueryDefinition definition() {
        try (InputStream resource = FofaClient.class.getResourceAsStream(
                "/META-INF/dex-connectors/fofa/operation-definitions.json")) {
            QueryDefinition definition = JSON.treeToValue(JSON.readTree(Objects.requireNonNull(resource))
                    .required("searchDomainAssets"), QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid FOFA operation definition", invalid);
        }
    }

    private static long nonnegative(JsonNode value) {
        if (value.isNull() || value.isTextual() && value.textValue().isEmpty()) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid FOFA connection setting");
        return value.longValue();
    }
}
