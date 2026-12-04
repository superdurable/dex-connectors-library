// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.JwtBearerAssertion;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;

import java.nio.charset.StandardCharsets;
import java.security.*;
import java.security.interfaces.RSAPrivateCrtKey;
import java.security.spec.RSAPublicKeySpec;
import java.time.Instant;
import java.util.*;

/** Private authorization material resolved anew for each SQL API request. */
public final class SnowflakeCredentials {
    private final String user;
    private final SecretString secret;

    private SnowflakeCredentials(String user, SecretString secret) {
        this.user = user;
        this.secret = Objects.requireNonNull(secret);
    }

    /** Bind an unencrypted RSA private key and the corresponding Snowflake login name. */
    public static SnowflakeCredentials keyPair(String user, SecretString privateKey) {
        if (!validIdentifier(user))
            throw new IllegalArgumentException("Invalid Snowflake user name");
        return new SnowflakeCredentials(user, privateKey);
    }

    /** Bind a Snowflake programmatic access token. */
    public static SnowflakeCredentials programmaticAccessToken(SecretString token) {
        if (token == null
                || token.reveal().isEmpty()
                || !ProviderHttp.isHeaderSafeCredential(token.reveal()))
            throw new IllegalArgumentException("Invalid Snowflake access token");
        return new SnowflakeCredentials(null, token);
    }

    static SnowflakeCredentials decode(ObjectNode fields) {
        fields.fields()
                .forEachRemaining(
                        entry -> {
                            if (!Arrays.asList(
                                                    "auth_method",
                                                    "user",
                                                    "private_key",
                                                    "programmatic_access_token")
                                            .contains(entry.getKey())
                                    || !(entry.getValue().isTextual() || entry.getValue().isNull()))
                                throw new IllegalArgumentException(
                                        "Invalid Snowflake credential fields");
                        });
        switch (fields.path("auth_method").asText("")) {
            case "":
            case "key-pair":
                return keyPair(
                        fields.path("user").asText(""),
                        new SecretString(fields.path("private_key").asText("")));
            case "programmatic-access-token":
                return programmaticAccessToken(
                        new SecretString(fields.path("programmatic_access_token").asText("")));
            default:
                throw new IllegalArgumentException("Unsupported Snowflake authentication method");
        }
    }

    static boolean validIdentifier(String value) {
        if (value == null
                || value.isEmpty()
                || value.getBytes(StandardCharsets.UTF_8).length > 255
                || value.indexOf('"') >= 0
                || value.codePoints().anyMatch(Character::isISOControl)) return false;
        int first = value.codePointAt(0), last = value.codePointBefore(value.length());
        return !(Character.isWhitespace(first)
                || Character.isSpaceChar(first)
                || Character.isWhitespace(last)
                || Character.isSpaceChar(last));
    }

    String tokenType() {
        return user == null ? "PROGRAMMATIC_ACCESS_TOKEN" : "KEYPAIR_JWT";
    }

    SecretString bearer(String account, Instant now) {
        if (user == null) return secret;
        try {
            RSAPrivateCrtKey key =
                    (RSAPrivateCrtKey) JwtBearerAssertion.parseRsaPrivateKeyPem(secret.reveal());
            PublicKey publicKey =
                    KeyFactory.getInstance("RSA")
                            .generatePublic(
                                    new RSAPublicKeySpec(
                                            key.getModulus(), key.getPublicExponent()));
            String fingerprint =
                    Base64.getEncoder()
                            .encodeToString(
                                    MessageDigest.getInstance("SHA-256")
                                            .digest(publicKey.getEncoded()));
            String subject = account + "." + user.toUpperCase(Locale.ROOT);
            ObjectNode claims =
                    SnowflakeClient.JSON
                            .createObjectNode()
                            .put("iss", subject + ".SHA256:" + fingerprint)
                            .put("sub", subject)
                            .put("iat", now.getEpochSecond())
                            .put("exp", now.plusSeconds(59 * 60).getEpochSecond());
            Base64.Encoder encoder = Base64.getUrlEncoder().withoutPadding();
            String header =
                    encoder.encodeToString(
                            "{\"alg\":\"RS256\",\"typ\":\"JWT\"}"
                                    .getBytes(StandardCharsets.US_ASCII));
            String unsigned =
                    header
                            + "."
                            + encoder.encodeToString(
                                    SnowflakeClient.JSON.writeValueAsBytes(claims));
            Signature signature = Signature.getInstance("SHA256withRSA");
            signature.initSign(key);
            signature.update(unsigned.getBytes(StandardCharsets.US_ASCII));
            return new SecretString(unsigned + "." + encoder.encodeToString(signature.sign()));
        } catch (GeneralSecurityException | RuntimeException | java.io.IOException invalid) {
            throw new IllegalArgumentException("Snowflake key-pair authorization failed");
        }
    }
}
