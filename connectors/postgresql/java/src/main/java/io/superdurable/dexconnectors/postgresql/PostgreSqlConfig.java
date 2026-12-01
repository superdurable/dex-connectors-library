// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.providerhttp.IpAddressLiterals;
import java.time.Duration;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;

/** Non-secret settings for a single PostgreSQL role and database. */
public final class PostgreSqlConfig {
    /** TLS policy to use when connecting to PostgreSQL. */
    public enum TlsMode {
        /** Encrypt the connection. */ REQUIRE("require"),
        /** Encrypt and verify the certificate chain. */ VERIFY_CA("verify-ca"),
        /** Encrypt and verify the chain and server identity. */ VERIFY_FULL("verify-full"),
        /** Allow plaintext for a local connection. */ DISABLE("disable");

        final String wire;

        TlsMode(String wire) { this.wire = wire; }

        static TlsMode parse(String name) {
            for (TlsMode mode : values()) if (mode.wire.equals(name)) return mode;
            throw new IllegalArgumentException("Invalid PostgreSQL sslMode");
        }
    }

    final String host;
    final int port;
    final String database;
    final String user;
    final TlsMode sslMode;
    final Duration connectTimeout;
    final Duration statementTimeout;
    final int maxRows;
    final int maxResponseBytes;

    /**
     * Use port 5432, required TLS, five-second timeouts, 1000 rows, and 1 MiB of row JSON.
     * @param host server name, IP address, or absolute socket directory
     * @param database PostgreSQL database name
     * @param user login role
     */
    public PostgreSqlConfig(String host, String database, String user) {
        this(host, 5432, database, user, TlsMode.REQUIRE, Duration.ofSeconds(5), Duration.ofSeconds(5), 1000, 1 << 20);
    }

    /**
     * Construct explicit settings. Zero uses the manifest default for a numeric limit, port or timeout.
     * The host is a single DNS name, IP or Unix socket directory. Plaintext requires a local host.
     *
     * @param host server name, IP address, or absolute socket directory
     * @param port TCP or socket port number from 1 to 65535
     * @param database PostgreSQL database name
     * @param user login role
     * @param sslMode TLS policy
     * @param connectTimeout budget for connection setup and authentication
     * @param statementTimeout per-statement server timeout, at least one millisecond
     * @param maxRows maximum number of returned rows, up to 100,000
     * @param maxResponseBytes maximum encoded row bytes, up to 16 MiB
     * @throws IllegalArgumentException for invalid names, nonlocal plaintext, or out-of-range limits
     */
    public PostgreSqlConfig(String host, int port, String database, String user, TlsMode sslMode,
            Duration connectTimeout, Duration statementTimeout, int maxRows, int maxResponseBytes) {
        this.host = checkedHost(host);
        this.port = port == 0 ? 5432 : port;
        this.database = checkedName(database);
        this.user = checkedName(user);
        this.sslMode = Objects.requireNonNull(sslMode);
        this.connectTimeout = connectTimeout.isZero() ? Duration.ofSeconds(5) : connectTimeout;
        this.statementTimeout = statementTimeout.isZero() ? Duration.ofSeconds(5) : statementTimeout;
        this.maxRows = maxRows == 0 ? 1000 : maxRows;
        this.maxResponseBytes = maxResponseBytes == 0 ? 1 << 20 : maxResponseBytes;
        if (this.port < 1 || this.port > 65535 || this.maxRows < 1 || this.maxRows > 100_000
                || this.maxResponseBytes < 1 || this.maxResponseBytes > 16 << 20
                || this.connectTimeout.isNegative() || this.connectTimeout.compareTo(Duration.ofMillis(Integer.MAX_VALUE)) > 0
                || this.statementTimeout.compareTo(Duration.ofMillis(1)) < 0
                || this.statementTimeout.compareTo(Duration.ofMillis(Integer.MAX_VALUE)) > 0) {
            throw new IllegalArgumentException("PostgreSQL port, timeout, or result limit is out of range");
        }
        if (sslMode == TlsMode.DISABLE && !isLocal(host)) {
            throw new IllegalArgumentException("PostgreSQL plaintext requires loopback or a Unix socket");
        }
    }

    static PostgreSqlConfig decode(JsonNode config) {
        String host = "", database = "", user = "";
        int port = 0, maxRows = 0, maxBytes = 0;
        TlsMode mode = TlsMode.REQUIRE;
        Duration connect = Duration.ZERO, statement = Duration.ZERO;
        Iterator<Map.Entry<String, JsonNode>> fields = config.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            if (value.isNull() || value.isTextual() && value.textValue().isEmpty()) continue;
            switch (field.getKey()) {
                case "host": host = text(value); break;
                case "port": port = integer(value); break;
                case "database": database = text(value); break;
                case "user": user = text(value); break;
                case "sslMode": mode = TlsMode.parse(text(value)); break;
                case "connectTimeout": connect = duration(value); break;
                case "statementTimeout": statement = duration(value); break;
                case "maxRows": maxRows = integer(value); break;
                case "maxResponseBytes": maxBytes = integer(value); break;
                default: throw new IllegalArgumentException("Unknown PostgreSQL connection setting");
            }
        }
        return new PostgreSqlConfig(host, port, database, user, mode, connect, statement, maxRows, maxBytes);
    }

    static int timeoutMillis(Duration duration) {
        return Math.toIntExact((duration.toNanos() + 999_999) / 1_000_000);
    }

    static int timeoutSeconds(Duration duration) {
        return Math.toIntExact((duration.toNanos() + 999_999_999) / 1_000_000_000);
    }

    private static String checkedHost(String host) {
        checkedName(host);
        if (!host.equals(host.trim()) || host.matches(".*[,= '\\\\].*") || host.contains("://")
                || (!host.startsWith("/") && (host.matches(".*[/?&#\\[\\]@%].*")
                    || host.indexOf(':') >= 0 && IpAddressLiterals.parse(host) == null))) {
            throw new IllegalArgumentException("PostgreSQL host must name one server or socket directory");
        }
        return host;
    }

    private static String checkedName(String name) {
        if (name == null || name.trim().isEmpty() || name.chars().anyMatch(Character::isISOControl)) {
            throw new IllegalArgumentException("PostgreSQL connection names must be nonblank and contain no controls");
        }
        return name;
    }

    private static boolean isLocal(String host) {
        if (host.startsWith("/") || host.equals("localhost")) return true;
        byte[] ip = IpAddressLiterals.parse(host);
        if (ip == null) return false;
        if (ip.length == 4) return ip[0] == 127;
        return ip.length == 16 && ip[15] == 1 && java.util.Arrays.equals(
                java.util.Arrays.copyOf(ip, 15), new byte[15]);
    }

    private static long nonnegative(JsonNode value) {
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid PostgreSQL numeric setting");
        return value.longValue();
    }

    private static int integer(JsonNode value) {
        return Math.toIntExact(nonnegative(value));
    }

    private static Duration duration(JsonNode value) {
        return Duration.ofNanos(nonnegative(value));
    }

    private static String text(JsonNode value) {
        if (!value.isTextual()) throw new IllegalArgumentException("Invalid PostgreSQL text setting");
        return value.textValue();
    }
}
