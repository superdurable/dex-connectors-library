// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.easyapi;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for EasyAPI read-only queries. */
public final class EasyAPIClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<EasyAPICredentials> credentials;
    private final ProviderHttpTransport transport;
    private static final String DEFAULT_BASE_URL = "https://fapiao-api.easyapi.com";
    private final String baseUrl;
    private final long byteLimit;

    /** Bind a call-time credential source and transport. The response size limit is in bytes. */
    public EasyAPIClient(
            String baseUrl,
            CredentialProvider<EasyAPICredentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static EasyAPIClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static EasyAPIClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static EasyAPIClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "easyapi".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("EasyAPI connection is missing"));
        if (!"easyapi".equals(selected.getProvider()))
            throw new IllegalArgumentException("EasyAPI connection provider differs");
        String baseUrl = DEFAULT_BASE_URL;
        long timeout = 15000000000L;
        long limit = 262144;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("invalid EasyAPI base URL");
                    if (!value.asText().isEmpty()) baseUrl = value.asText();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid EasyAPI timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid EasyAPI response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown EasyAPI configuration field");
            }
        }
        ProjectCredentialProvider<EasyAPICredentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("easyapi", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("app_key").isTextual()
                                    || !material.path("app_secret").isTextual())
                                throw new IllegalArgumentException(
                                        "invalid EasyAPI credential fields");
                            return new EasyAPICredentials(
                                    new SecretString(material.get("app_key").asText()),
                                    new SecretString(material.get("app_secret").asText()));
                        },
                        null);
        return new EasyAPIClient(
                baseUrl,
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit);
    }

    /** Bind the read-only shop query. */
    public Query<QueryShopInput, ShopResult> queryShop() {
        return new QueryShopQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid EasyAPI operation definition", error);
        }
    }

    EasyAPICredentials resolveCredentials(Call call) throws IOException, InterruptedException {
        EasyAPICredentials resolved;
        try {
            resolved = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (resolved == null
                || !validCredential(resolved.appKey.reveal())
                || !validCredential(resolved.appSecret.reveal())) throw new CredentialFailure();
        return resolved;
    }

    private static boolean validCredential(String value) {
        return !value.isEmpty()
                && value.getBytes(java.nio.charset.StandardCharsets.UTF_8).length <= 2048
                && !isSpace(value.codePointAt(0))
                && !isSpace(value.codePointBefore(value.length()));
    }

    private static boolean isSpace(int c) {
        return c >= 9 && c <= 13 || c == 32 || c == 0x85 || Character.isSpaceChar(c);
    }

    ProviderHttpResponse send(EasyAPICredentials credentials, String taxNumber)
            throws IOException, InterruptedException {
        Map<String, List<String>> query = new TreeMap<>();
        query.put("appKey", Collections.singletonList(credentials.appKey.reveal()));
        query.put("appSecret", Collections.singletonList(credentials.appSecret.reveal()));
        query.put("taxNumber", Collections.singletonList(taxNumber));
        String url = baseUrl + "/shop/query?" + ProviderHttp.encodeQueryValues(query);
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", url)
                        .header("Accept", "application/json")
                        .build());
    }

    static final class CredentialFailure extends IOException {
        CredentialFailure() {
            super("EasyAPI credentials are unavailable or invalid");
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                EasyAPIClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/easyapi/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid EasyAPI resource", e);
        }
    }
}
