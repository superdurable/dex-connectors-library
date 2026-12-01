// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Bind OAuth-authenticated HTTP operations to immutable connection settings. */
public final class OAuth2HttpClient {
    static final String PROVIDER = "oauth2-http";
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = resource("refresh-authorization.json");
    private static final String USER_AGENT = "superdurable-dex-oauth2-http-connector/0.1";
    private final OAuth2HttpConfig config;
    private final CredentialProvider<OAuth2HttpCredentials> credentials;
    private final ManifestCredentialRefreshDriver<OAuth2HttpCredentials> refresh;
    private final ProviderHttpTransport transport;

    /** Create a connection with SDK-enforced address policy and redirect protection. */
    public OAuth2HttpClient(
            OAuth2HttpConfig config, CredentialProvider<OAuth2HttpCredentials> credentials) {
        this(
                config,
                credentials,
                new ProviderHttpClient(config.requestTimeout, AddressPolicy.PRIVATE_NETWORK_HTTP));
    }

    OAuth2HttpClient(
            OAuth2HttpConfig config,
            CredentialProvider<OAuth2HttpCredentials> credentials,
            ProviderHttpTransport transport) {
        this.config = Objects.requireNonNull(config);
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.refresh =
                new ManifestCredentialRefreshDriver<>(
                        "OAuth 2.0 API",
                        AUTHORIZATION,
                        OAuth2HttpCredentials.FIELDS,
                        transport,
                        config.grantSettings,
                        Instant::now);
    }

    /** Bind a named project connection, with coordinated OAuth renewal and guarded HTTP. */
    public static OAuth2HttpClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration selected = null;
        for (ConnectionConfiguration entry : project.getConfiguration().getConnections()) {
            if (!PROVIDER.equals(entry.getConnectorId()) || !name.equals(entry.getConnectionName()))
                continue;
            if (selected != null || !PROVIDER.equals(entry.getProvider()))
                throw new IllegalArgumentException("Invalid OAuth HTTP project connection");
            selected = entry;
        }
        if (selected == null)
            throw new IllegalArgumentException("Missing OAuth HTTP project connection");
        return new OAuth2HttpClient(
                OAuth2HttpConfig.fromProjectSettings(selected.getConfiguration()),
                OAuth2HttpCredentials.fromProject(project, name));
    }

    /** Bind the repeat-safe request Mutation to this connection. */
    public Mutation<SendRequestInput, SendRequestOutput> sendRequest() {
        return new SendRequestOperation(this);
    }

    /** Bind the POST Mutation with a durable claim and a single possible send. */
    public Mutation<PostNonIdempotentInput, SendRequestOutput> postNonIdempotent() {
        return new PostNonIdempotentOperation(this);
    }

    RequestPlan plan(SendRequestInput input) {
        return RequestPlan.create(input, config.apiBase, config.maxBodyBytes);
    }

    OAuth2HttpCredentials resolve(Call call) throws IOException, InterruptedException {
        return Credentials.resolveCredential(credentials, call, refresh);
    }

    OAuth2HttpCredentials resolveAfterRejection(Call call)
            throws IOException, InterruptedException {
        return Credentials.resolveCredentialAfterRejection(credentials, call, refresh);
    }

    HttpExchange exchange(Call call, RequestPlan plan, OAuth2HttpCredentials keys, long deadline)
            throws IOException, InterruptedException {
        long remaining = deadline - System.nanoTime();
        if (remaining <= 0) throw new ProviderTransportException(true, null, null);
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder(plan.method, plan.target)
                        .timeout(
                                Duration.ofNanos(
                                        Math.min(remaining, config.requestTimeout.toNanos())));
        plan.headers.forEach(
                (header, value) -> {
                    if (!header.equalsIgnoreCase(plan.idempotencyHeader)
                            && !("User-Agent".equalsIgnoreCase(header) && value.isEmpty())) {
                        request.header(header, value);
                    }
                });
        if (plan.headers.getOrDefault("User-Agent", "").isEmpty()
                && !"User-Agent".equalsIgnoreCase(plan.idempotencyHeader)) {
            request.header("User-Agent", USER_AGENT);
        }
        request.header("Authorization", "Bearer " + keys.accessToken.reveal());
        if (!plan.idempotencyHeader.isEmpty())
            request.header(plan.idempotencyHeader, call.getIdempotencyKey());
        if (plan.body.length != 0) request.body(plan.body);
        ProviderHttpResponse response = transport.send(request.build());
        byte[] prefix = response.readPrefix(config.maxBodyBytes + 1);
        boolean truncated = prefix.length > config.maxBodyBytes;
        byte[] body = truncated ? Arrays.copyOf(prefix, config.maxBodyBytes) : prefix;
        return new HttpExchange(response.getStatusCode(), response.getHeaders(), body, truncated);
    }

    static MutationDefinition definition(String operation) {
        try {
            MutationDefinition definition =
                    JSON.treeToValue(DEFINITIONS.required(operation), MutationDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException malformed) {
            throw new IllegalStateException("Invalid OAuth HTTP Mutation definition", malformed);
        }
    }

    private static JsonNode resource(String name) {
        try (InputStream input =
                OAuth2HttpClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/superdurable/oauth2-http/" + name)) {
            return JSON.readTree(Objects.requireNonNull(input));
        } catch (IOException malformed) {
            throw new IllegalStateException("Invalid OAuth HTTP manifest resource", malformed);
        }
    }
}
