// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.projectconfig.RefreshingProjectCredentialProvider;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

/** OAuth material for a Confluence Cloud grant. Keep it outside Flow input and output. */
public final class ConfluenceCredentials {
    private final String clientId;
    private final SecretString clientSecret;
    private final SecretString refreshToken;
    final SecretString accessToken;

    /** Build credential material for an Atlassian OAuth app and its token pair. */
    public ConfluenceCredentials(String clientId, SecretString clientSecret, SecretString accessToken,
            SecretString refreshToken) {
        this.clientId = Objects.requireNonNull(clientId);
        this.clientSecret = Objects.requireNonNull(clientSecret);
        this.accessToken = Objects.requireNonNull(accessToken);
        this.refreshToken = Objects.requireNonNull(refreshToken);
    }

    /** Resolve and refresh credentials for an installed Confluence connection. */
    public static RefreshingProjectCredentialProvider<ConfluenceCredentials> fromProject(
            LoadedProject project, String name) {
        return new RefreshingProjectCredentialProvider<>(
                project.getConnections(), new ConnectionKey("confluence", name),
                fields -> decode(fields, false), ConfluenceCredentials::encode,
                fields -> decode(fields, true));
    }

    static final CredentialFieldAccessor<ConfluenceCredentials> FIELDS =
            new CredentialFieldAccessor<ConfluenceCredentials>() {
                private final Set<String> fields = Collections.unmodifiableSet(new HashSet<>(
                        Arrays.asList("oauth_client_id", "oauth_client_secret", "access_token", "refresh_token")));

                @Override public Set<String> getCredentialFieldNames() {
                    return fields;
                }

                @Override public String readAuthMethodId(ConfluenceCredentials credentials) {
                    return "oauth2";
                }

                @Override public String readCredentialField(ConfluenceCredentials credentials, String field) {
                    switch (field) {
                        case "oauth_client_id": return credentials.clientId;
                        case "oauth_client_secret": return credentials.clientSecret.reveal();
                        case "access_token": return credentials.accessToken.reveal();
                        case "refresh_token": return credentials.refreshToken.reveal();
                        default: return "";
                    }
                }

                @Override public ConfluenceCredentials withCredentialFields(
                        ConfluenceCredentials credentials, Map<String, String> replacements) {
                    Map<String, String> values = new HashMap<>();
                    for (String name : fields) {
                        values.put(name, replacements.getOrDefault(name, readCredentialField(credentials, name)));
                    }
                    return fromFields(values);
                }
            };

    boolean isAccessTokenValid() {
        return ProviderHttp.isHeaderSafeCredential(accessToken.reveal());
    }

    boolean containsSecret(String text) {
        for (SecretString secret : Arrays.asList(clientSecret, accessToken, refreshToken)) {
            String value = secret.reveal();
            if (!value.isEmpty() && text.contains(value)) return true;
        }
        return false;
    }

    private static ObjectNode encode(ConfluenceCredentials credential) {
        ObjectNode fields = JsonNodeFactory.instance.objectNode().put("auth_method", "oauth2");
        for (String name : FIELDS.getCredentialFieldNames()) {
            String value = FIELDS.readCredentialField(credential, name);
            if (!value.isEmpty()) fields.put(name, value);
        }
        return fields;
    }

    private static ConfluenceCredentials decode(ObjectNode fields, boolean shared) {
        Map<String, String> values = new HashMap<>();
        Iterator<Map.Entry<String, JsonNode>> entries = fields.fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> field = entries.next();
            if (!FIELDS.getCredentialFieldNames().contains(field.getKey()) && !"auth_method".equals(field.getKey()))
                throw new IllegalArgumentException("Unknown Confluence credential field");
            if (field.getValue().isNull()) continue;
            if (!field.getValue().isTextual()) throw new IllegalArgumentException("Invalid Confluence credential field");
            values.put(field.getKey(), field.getValue().textValue());
        }
        String method = values.getOrDefault("auth_method", "");
        ConfluenceCredentials credentials = fromFields(values);
        if ((!method.isEmpty() && !"oauth2".equals(method)) || (!shared && (credentials.clientId.isEmpty()
                || credentials.clientSecret.reveal().isEmpty() || credentials.refreshToken.reveal().isEmpty()))
                || !credentials.isAccessTokenValid()) {
            throw new IllegalArgumentException("Incomplete Confluence credentials");
        }
        return credentials;
    }

    private static ConfluenceCredentials fromFields(Map<String, String> values) {
        return new ConfluenceCredentials(
                values.getOrDefault("oauth_client_id", ""),
                new SecretString(values.getOrDefault("oauth_client_secret", "")),
                new SecretString(values.getOrDefault("access_token", "")),
                new SecretString(values.getOrDefault("refresh_token", "")));
    }
}
