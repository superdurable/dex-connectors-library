// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import static java.util.Objects.requireNonNull;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import java.util.*;

/** Immutable Pipedrive credentials for a personal API token or company OAuth authorization. */
public final class PipedriveCredentials {
    static final String API_TOKEN = "api-token";
    static final String OAUTH = "pipedrive-oauth";
    private static final Set<String> NAMES =
            Collections.unmodifiableSet(
                    new HashSet<>(
                            Arrays.asList(
                                    "api_token",
                                    "oauth_client_id",
                                    "oauth_client_secret",
                                    "access_token",
                                    "refresh_token",
                                    "api_domain")));
    private final String method;
    private final Map<String, String> material;

    private PipedriveCredentials(String method, Map<String, String> material) {
        this.method = method;
        this.material = Collections.unmodifiableMap(material);
    }

    /** Bind a personal API token without enabling OAuth renewal. */
    public static PipedriveCredentials apiToken(SecretString token) {
        return new PipedriveCredentials(
                API_TOKEN, Collections.singletonMap("api_token", requireNonNull(token).reveal()));
    }

    /** Bind an OAuth app, its tokens, and the company API domain returned by authorization. */
    public static PipedriveCredentials oauth(
            String clientId,
            SecretString clientSecret,
            SecretString accessToken,
            SecretString refreshToken,
            String apiDomain) {
        Map<String, String> fields = new HashMap<>();
        fields.put("oauth_client_id", requireNonNull(clientId));
        fields.put("oauth_client_secret", requireNonNull(clientSecret).reveal());
        fields.put("access_token", requireNonNull(accessToken).reveal());
        fields.put("refresh_token", requireNonNull(refreshToken).reveal());
        fields.put("api_domain", requireNonNull(apiDomain));
        return new PipedriveCredentials(OAUTH, fields);
    }

    static RefreshingProjectCredentialProvider<PipedriveCredentials> fromProject(
            LoadedProject project, ConnectionConfiguration connection) {
        return new RefreshingProjectCredentialProvider<>(
                project.getConnections(),
                new ConnectionKey("pipedrive", connection.getConnectionName()),
                fields -> decode(fields, connection.getAuthMethodId()),
                PipedriveCredentials::encode,
                fields -> decode(fields, connection.getAuthMethodId()));
    }

    boolean isOAuth() {
        return OAUTH.equals(method);
    }

    String apiDomain() {
        return material.getOrDefault("api_domain", "");
    }

    String token() {
        return material.getOrDefault(isOAuth() ? "access_token" : "api_token", "");
    }

    boolean containsSecret(String text) {
        for (String name :
                Arrays.asList(
                        "api_token", "access_token", "refresh_token", "oauth_client_secret")) {
            String value = material.getOrDefault(name, "");
            if (!value.isEmpty() && text.contains(value)) return true;
        }
        return false;
    }

    private static PipedriveCredentials decode(ObjectNode raw, String selectedMethod) {
        Map<String, String> fields = new HashMap<>();
        raw.fields()
                .forEachRemaining(
                        field -> {
                            String name = field.getKey();
                            JsonNode value = field.getValue();
                            if (!(NAMES.contains(name) || "auth_method".equals(name))
                                    || !(value.isTextual() || value.isNull()))
                                throw new IllegalArgumentException(
                                        "Invalid Pipedrive credential material");
                            if (value.isTextual() && !value.textValue().isEmpty())
                                fields.put(name, value.textValue());
                        });
        String storedMethod = fields.remove("auth_method");
        if (storedMethod != null
                && !selectedMethod.isEmpty()
                && !selectedMethod.equals(storedMethod))
            throw new IllegalArgumentException(
                    "Pipedrive credential authorization differs from the connection");
        String method = storedMethod == null ? selectedMethod : storedMethod;
        if (method.isEmpty()) method = API_TOKEN;
        if (!(API_TOKEN.equals(method) || OAUTH.equals(method))
                || (fields.containsKey("api_token") && fields.size() > 1)
                || (OAUTH.equals(method) && fields.containsKey("api_token"))
                || (API_TOKEN.equals(method) && !fields.containsKey("api_token")))
            throw new IllegalArgumentException("Invalid Pipedrive credential authorization method");
        return new PipedriveCredentials(method, fields);
    }

    private static ObjectNode encode(PipedriveCredentials keys) {
        ObjectNode result = PipedriveClient.JSON.createObjectNode();
        result.put("auth_method", keys.method);
        keys.material.forEach(result::put);
        return result;
    }

    static final CredentialFieldAccessor<PipedriveCredentials> FIELDS =
            new CredentialFieldAccessor<PipedriveCredentials>() {
                public Set<String> getCredentialFieldNames() {
                    return NAMES;
                }

                public String readCredentialField(PipedriveCredentials keys, String name) {
                    return keys.material.getOrDefault(name, "");
                }

                public PipedriveCredentials withCredentialFields(
                        PipedriveCredentials keys, Map<String, String> changes) {
                    Map<String, String> replacement = new HashMap<>(keys.material);
                    replacement.putAll(changes);
                    return new PipedriveCredentials(keys.method, replacement);
                }

                public String readAuthMethodId(PipedriveCredentials keys) {
                    return keys.method;
                }
            };
}
