// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Klaviyo profile queries and event submissions. */
public final class KlaviyoClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String BASE_URL = "https://a.klaviyo.com/api";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final int byteLimit;

    /** Use the public API, a fifteen-second request timeout, and a 2 MiB response limit. */
    public KlaviyoClient(CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                BASE_URL,
                new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
                2 << 20);
    }

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public KlaviyoClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Klaviyo endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static KlaviyoClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "klaviyo".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Klaviyo connection is missing"));
        if (!"klaviyo".equals(selected.getProvider()))
            throw new IllegalArgumentException("Klaviyo connection provider differs");
        long timeout = 15000000000L;
        String baseUrl = "https://a.klaviyo.com/api";
        int limit = 2097152;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Klaviyo base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() <= 0)
                        throw new IllegalArgumentException("Invalid Klaviyo timeout setting");
                    timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Klaviyo response limit");
                    limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Klaviyo configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("klaviyo", connectionName),
                        material -> {
                            JsonNode token = material.get("private_api_key");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException("Invalid Klaviyo credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new KlaviyoClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Bind the query for a single Klaviyo profile. */
    public Query<GetProfileInput, Profile> getProfile() {
        return new ProfileQueries.Lookup(this);
    }

    /** Bind a paginated profile query. */
    public Query<ListProfilesInput, ProfilesPage> listProfiles() {
        return new ProfileQueries.Directory(this);
    }

    /** Bind a deduplicated event submission. */
    public Mutation<CreateEventInput, EventAcceptance> createEvent() {
        return new EventSubmission(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Klaviyo operation definition", error);
        }
    }

    ProviderHttpResponse send(Call call, String method, String path, byte[] body)
            throws IOException, InterruptedException {
        SecretString key;
        try {
            key = credentials.resolve(call);
        } catch (ReauthorizationRequiredException
                | ObjectNotFoundException
                | ConnectionNotSelectedException
                | CredentialBrokerRejectedException
                | IllegalArgumentException e) {
            throw new CredentialFailure(FailureKind.AUTHENTICATION);
        } catch (IOException | RuntimeException e) {
            throw new CredentialFailure(FailureKind.AVAILABILITY);
        }
        if (key == null || !ProviderHttp.isHeaderSafeCredential(key.reveal()))
            throw new CredentialFailure(FailureKind.AUTHENTICATION);
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder(method, baseUrl + path)
                        .header("Accept", "application/vnd.api+json")
                        .header("Content-Type", "application/vnd.api+json")
                        .header("Revision", "2026-10-15")
                        .header("Authorization", "Klaviyo-API-Key " + key.reveal());
        if (body != null) request.body(body);
        return transport.send(request.build());
    }

    static final class CredentialFailure extends IOException {
        final FailureKind kind;

        CredentialFailure(FailureKind kind) {
            super("Klaviyo credential lookup failed");
            this.kind = kind;
        }
    }

    static boolean retries(int status) {
        return status == 408 || status == 409 || status == 429 || status >= 500;
    }

    static Duration retryDelay(ProviderHttpResponse response) {
        return ProviderHttp.parseRetryAfter(
                response.getHeaders().first("Retry-After"), Instant.now());
    }

    static FailureKind rejection(int status) {
        return status == 401
                ? FailureKind.AUTHENTICATION
                : status == 403 ? FailureKind.AUTHORIZATION : FailureKind.PROVIDER_REJECTION;
    }

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                KlaviyoClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/klaviyo/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Klaviyo resource", e);
        }
    }
}
