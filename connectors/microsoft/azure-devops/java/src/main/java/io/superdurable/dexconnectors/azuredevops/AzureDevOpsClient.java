// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

/** Shared binding for Azure DevOps read-only queries. */
public final class AzureDevOpsClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /** Bind an organization URL and resolve its PAT on every request. */
    public AzureDevOpsClient(String baseUrl, CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                baseUrl,
                new ProviderHttpClient(Duration.ofSeconds(15), policy(baseUrl)),
                1048576);
    }

    private static AddressPolicy policy(String baseUrl) {
        return ProviderHttp.validateBaseUrl(baseUrl).startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                : AddressPolicy.PUBLIC_HTTPS;
    }

    /**
     * Bind a base URL and transport with a positive limit in bytes for each successful response.
     */
    public AzureDevOpsClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Azure DevOps endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static AzureDevOpsClient fromProject(LoadedProject project, String connectionName) {
        String baseUrl = "";
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "azure-devops".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Azure DevOps connection is missing"));
        if (!"azure-devops".equals(selected.getProvider()))
            throw new IllegalArgumentException("Azure DevOps connection provider differs");
        long timeout = 15000000000L;
        long limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Azure DevOps base URL");
                    if (!value.textValue().isEmpty())
                        baseUrl = ProviderHttp.validateBaseUrl(value.textValue());
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Azure DevOps timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Azure DevOps response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Azure DevOps configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("azure-devops", connectionName),
                        material -> {
                            if (material.size() != 1
                                    || !material.path("personal_access_token").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(
                                    material.get("personal_access_token").textValue());
                        },
                        null);
        return new AzureDevOpsClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Read one Azure DevOps work item. */
    public Query<GetWorkItemInput, WorkItemMetadata> getWorkItem() {
        return new AzureDevOpsQuery.GetWorkItem(this);
    }

    /** List a page of Azure DevOps projects. */
    public Query<ListProjectsInput, Projects> listProjects() {
        return new AzureDevOpsQuery.ListProjects(this);
    }

    /** Query work item IDs using WIQL. */
    public Query<QueryWorkItemsInput, WorkItemIDs> queryWorkItems() {
        return new AzureDevOpsQuery.QueryWorkItems(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Azure DevOps operation definition", error);
        }
    }

    String resolveToken(Call call) throws IOException, InterruptedException {
        SecretString account;
        try {
            account = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure("connection credentials are unavailable or invalid");
        }
        if (account == null || !ProviderHttp.isHeaderSafeCredential(account.reveal()))
            throw new CredentialFailure("connection credentials are unavailable or invalid");
        return account.reveal();
    }

    ProviderHttpResponse send(String token, String path, byte[] body)
            throws IOException, InterruptedException {
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder(body == null ? "GET" : "POST", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("User-Agent", "Dex Connector (https://superdurable.io)")
                        .header("Authorization", "Basic " + basicPassword(token));
        if (body != null) request.header("Content-Type", "application/json").body(body);
        return transport.send(request.build());
    }

    static String basicPassword(String token) {
        return Base64.getEncoder()
                .encodeToString((":" + token).getBytes(StandardCharsets.US_ASCII));
    }

    static final class CredentialFailure extends IOException {
        CredentialFailure(String message) {
            super(message);
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                AzureDevOpsClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/microsoft/azure-devops/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Azure DevOps resource", e);
        }
    }
}
