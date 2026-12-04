// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Netlify site and deploy operations. */
public final class NetlifyClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String BASE_URL = "https://api.netlify.com/api/v1";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final int byteLimit;

    /** Use the public API, a 15-second request timeout, and a 2 MiB response limit. */
    public NetlifyClient(CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                BASE_URL,
                new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
                2 << 20);
    }

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public NetlifyClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl).replaceAll("/+$", "");
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Netlify endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static NetlifyClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "netlify".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "Netlify connection is missing"));
        if (!"netlify".equals(selected.getProvider()))
            throw new IllegalArgumentException("Netlify connection provider differs");
        long timeout = 15000000000L;
        String baseUrl = BASE_URL;
        int limit = 2097152;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Netlify base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual()) {
                        long nanos = GoDurations.parse(value.textValue()).toNanos();
                        if (nanos < 0)
                            throw new IllegalArgumentException("Invalid Netlify timeout");
                        if (nanos > 0) timeout = nanos;
                        break;
                    }
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Netlify timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Netlify response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Netlify configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("netlify", connectionName),
                        material -> {
                            JsonNode token = material.get("access_token");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException("Invalid Netlify credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new NetlifyClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** List the first page of accessible sites. */
    public Query<ListSitesInput, SitesPage> listSites() {
        return new NetlifyOperation<ListSitesInput, SitesPage>(
                        this,
                        "listSites",
                        "GET",
                        200,
                        "listed",
                        new SitesPage(null),
                        input -> "/sites",
                        (input, body) ->
                                new SitesPage(NetlifyResponses.page(body, NetlifyResponses::site)))
                .asQuery();
    }

    /** List deploys belonging to a site. */
    public Query<ListDeploysInput, DeploysPage> listDeploys() {
        return new NetlifyOperation<ListDeploysInput, DeploysPage>(
                        this,
                        "listDeploys",
                        "GET",
                        200,
                        "listed",
                        new DeploysPage(null),
                        input -> {
                            if (input == null || input.siteId.trim().isEmpty())
                                throw new IllegalArgumentException("siteId is required");
                            return "/sites/" + segment(input.siteId) + "/deploys";
                        },
                        (input, body) ->
                                new DeploysPage(
                                        NetlifyResponses.page(body, NetlifyResponses::deploy)))
                .asQuery();
    }

    /** Read the selected Netlify site. */
    public Query<GetSiteInput, Site> getSite() {
        return new NetlifyOperation<GetSiteInput, Site>(
                        this,
                        "getSite",
                        "GET",
                        200,
                        "found",
                        new Site(null, null, null, null),
                        input -> {
                            if (input == null || input.siteId.trim().isEmpty())
                                throw new IllegalArgumentException("siteId is required");
                            return "/sites/" + segment(input.siteId);
                        },
                        (input, body) -> NetlifyResponses.site(body))
                .asQuery();
    }

    /** Read one deploy belonging to a site. */
    public Query<GetDeployInput, Deploy> getDeploy() {
        return new NetlifyOperation<GetDeployInput, Deploy>(
                        this,
                        "getDeploy",
                        "GET",
                        200,
                        "found",
                        new Deploy(null, null, null, null),
                        input -> {
                            if (input == null
                                    || input.siteId.trim().isEmpty()
                                    || input.deployId.trim().isEmpty())
                                throw new IllegalArgumentException(
                                        "siteId and deployId are required");
                            return "/sites/"
                                    + segment(input.siteId)
                                    + "/deploys/"
                                    + segment(input.deployId);
                        },
                        (input, body) -> NetlifyResponses.deploy(body))
                .asQuery();
    }

    /** Delete the selected Netlify site. */
    public Mutation<DeleteSiteInput, DeletedSite> deleteSite() {
        return new NetlifyOperation<DeleteSiteInput, DeletedSite>(
                        this,
                        "deleteSite",
                        "DELETE",
                        204,
                        "deleted",
                        new DeletedSite(null),
                        input -> {
                            if (input == null || input.siteId.trim().isEmpty())
                                throw new IllegalArgumentException("siteId is required");
                            return "/sites/" + segment(input.siteId);
                        },
                        (input, body) -> NetlifyResponses.deleted(body, input.siteId))
                .asMutation();
    }

    /** Cancel the selected Netlify deploy. */
    public Mutation<CancelDeployInput, Deploy> cancelDeploy() {
        return new NetlifyOperation<CancelDeployInput, Deploy>(
                        this,
                        "cancelDeploy",
                        "POST",
                        201,
                        "cancelled",
                        new Deploy(null, null, null, null),
                        input -> {
                            if (input == null || input.deployId.trim().isEmpty())
                                throw new IllegalArgumentException("deployId is required");
                            return "/deploys/" + segment(input.deployId) + "/cancel";
                        },
                        (input, body) -> NetlifyResponses.deploy(body))
                .asMutation();
    }

    private static String segment(String value) {
        StringBuilder path = new StringBuilder();
        for (byte b : value.getBytes(java.nio.charset.StandardCharsets.UTF_8)) {
            int c = b & 255;
            if (c >= 'a' && c <= 'z'
                    || c >= 'A' && c <= 'Z'
                    || c >= '0' && c <= '9'
                    || "-._~$&+:=@".indexOf(c) >= 0) path.append((char) c);
            else
                path.append('%')
                        .append("0123456789ABCDEF".charAt(c / 16))
                        .append("0123456789ABCDEF".charAt(c % 16));
        }
        return path.toString();
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Netlify operation definition", error);
        }
    }

    SecretString resolveKey(Call call) throws CredentialFailure, InterruptedException {
        SecretString key;
        try {
            key = credentials.resolve(call);
        } catch (IOException | RuntimeException error) {
            throw new CredentialFailure();
        }
        if (key == null
                || key.reveal().isEmpty()
                || !ProviderHttp.isHeaderSafeCredential(key.reveal()))
            throw new CredentialFailure();
        return key;
    }

    ProviderHttpResponse send(SecretString key, String method, String path) throws IOException {
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder(method, baseUrl + path)
                        .header("Accept", "application/json")
                        .header("Authorization", "Bearer " + key.reveal());
        return transport.send(request.build());
    }

    static final class CredentialFailure extends IOException {}

    static Duration retryDelay(ProviderHttpResponse response) {
        return ProviderHttp.parseRetryAfter(
                response.getHeaders().first("Retry-After"), Instant.now());
    }

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                NetlifyClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/netlify/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Netlify resource", e);
        }
    }
}
