// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleforms;

import com.fasterxml.jackson.databind.node.*;

import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;

import java.util.*;

/** Google OAuth or Workspace delegated credential material, resolved outside Flow state. */
public final class FormsCredentials {
    private final String method, clientId, user;
    private final SecretString clientSecret, refreshToken, key;
    final SecretString accessToken;

    private FormsCredentials(
            String method,
            String id,
            SecretString secret,
            SecretString token,
            SecretString refresh,
            SecretString key,
            String user) {
        this.method = method;
        clientId = Objects.requireNonNull(id);
        clientSecret = Objects.requireNonNull(secret);
        accessToken = Objects.requireNonNull(token);
        refreshToken = Objects.requireNonNull(refresh);
        this.key = Objects.requireNonNull(key);
        this.user = Objects.requireNonNull(user);
    }

    /** Construct credentials for an interactive Google OAuth grant. */
    public static FormsCredentials oauth(
            String clientId,
            SecretString clientSecret,
            SecretString accessToken,
            SecretString refreshToken) {
        return new FormsCredentials(
                "google-oauth",
                clientId,
                clientSecret,
                accessToken,
                refreshToken,
                new SecretString(""),
                "");
    }

    /** Construct credentials for a Workspace domain-wide delegation grant. */
    public static FormsCredentials delegated(
            SecretString serviceAccountKey, String user, SecretString accessToken) {
        return new FormsCredentials(
                "workspace-domain-delegation",
                "",
                new SecretString(""),
                accessToken,
                new SecretString(""),
                serviceAccountKey,
                user);
    }

    /**
     * Resolve current credentials and persist refreshed tokens in the named Dex project connection.
     */
    public static RefreshingProjectCredentialProvider<FormsCredentials> fromProject(
            LoadedProject project, String name) {
        return new RefreshingProjectCredentialProvider<>(
                project.getConnections(),
                new ConnectionKey("google-forms", name),
                fields -> decode(fields, false),
                FormsCredentials::encode,
                fields -> decode(fields, true));
    }

    private static ObjectNode encode(FormsCredentials c) {
        ObjectNode out = JsonNodeFactory.instance.objectNode().put("auth_method", c.method);
        for (String name : FIELDS.getCredentialFieldNames()) {
            String value = FIELDS.readCredentialField(c, name);
            if (!value.isEmpty()) out.put(name, value);
        }
        return out;
    }

    private static FormsCredentials decode(ObjectNode fields, boolean shared) {
        Map<String, String> values = new HashMap<>();
        fields.fields()
                .forEachRemaining(
                        entry -> {
                            if (!"auth_method".equals(entry.getKey())
                                    && !FIELDS.getCredentialFieldNames().contains(entry.getKey()))
                                throw new IllegalArgumentException(
                                        "Unknown Google Forms credential field");
                            if (!entry.getValue().isNull()) {
                                if (!entry.getValue().isTextual())
                                    throw new IllegalArgumentException(
                                            "Invalid Google Forms credential field");
                                values.put(entry.getKey(), entry.getValue().textValue());
                            }
                        });
        String method = values.getOrDefault("auth_method", "");
        if (method.isEmpty()) method = "google-oauth";
        FormsCredentials c = fromFields(method, values);
        boolean valid =
                "google-oauth".equals(method)
                        ? !c.clientId.isEmpty()
                                && !c.accessToken.reveal().isEmpty()
                                && (shared
                                        || (!c.clientSecret.reveal().isEmpty()
                                                && !c.refreshToken.reveal().isEmpty()))
                        : "workspace-domain-delegation".equals(method)
                                && !c.user.isEmpty()
                                && !(shared ? c.accessToken : c.key).reveal().isEmpty();
        if (!valid) throw new IllegalArgumentException("Incomplete Google Forms credentials");
        return c;
    }

    private static FormsCredentials fromFields(String method, Map<String, String> m) {
        SecretString token = new SecretString(m.getOrDefault("access_token", ""));
        if ("workspace-domain-delegation".equals(method))
            return delegated(
                    new SecretString(m.getOrDefault("service_account_key", "")),
                    m.getOrDefault("delegated_user", ""),
                    token);
        return oauth(
                m.getOrDefault("oauth_client_id", ""),
                new SecretString(m.getOrDefault("oauth_client_secret", "")),
                token,
                new SecretString(m.getOrDefault("refresh_token", "")));
    }

    boolean canRead() {
        return ProviderHttp.isHeaderSafeCredential(accessToken.reveal());
    }

    boolean containsSecret(String value) {
        for (SecretString item : Arrays.asList(accessToken, clientSecret, refreshToken, key)) {
            String key = item.reveal();
            if (!key.isEmpty() && value.contains(key)) return true;
        }
        return false;
    }

    static final CredentialFieldAccessor<FormsCredentials> FIELDS =
            new CredentialFieldAccessor<FormsCredentials>() {
                private final Set<String> fields =
                        Collections.unmodifiableSet(
                                new HashSet<>(
                                        Arrays.asList(
                                                "oauth_client_id",
                                                "oauth_client_secret",
                                                "access_token",
                                                "refresh_token",
                                                "service_account_key",
                                                "delegated_user")));

                public Set<String> getCredentialFieldNames() {
                    return fields;
                }

                public String readAuthMethodId(FormsCredentials c) {
                    return c.method;
                }

                public String readCredentialField(FormsCredentials c, String field) {
                    switch (field) {
                        case "oauth_client_id":
                            return c.clientId;
                        case "oauth_client_secret":
                            return c.clientSecret.reveal();
                        case "access_token":
                            return c.accessToken.reveal();
                        case "refresh_token":
                            return c.refreshToken.reveal();
                        case "service_account_key":
                            return c.key.reveal();
                        case "delegated_user":
                            return c.user;
                        default:
                            return "";
                    }
                }

                public FormsCredentials withCredentialFields(
                        FormsCredentials c, Map<String, String> replacements) {
                    Map<String, String> values = new HashMap<>();
                    for (String name : fields)
                        values.put(
                                name,
                                replacements.getOrDefault(name, readCredentialField(c, name)));
                    return fromFields(c.method, values);
                }
            };
}
