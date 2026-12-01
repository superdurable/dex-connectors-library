// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.providerhttp.IpAddressLiterals;
import java.time.Duration;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;

/** Non-secret settings for a single SQL Server role and database. */
public final class SqlServerConfig {
    /** TLS policy to use when connecting to SQL Server. */
    public enum Encryption {
        /** Require encrypted TDS 7.4 and verify the server certificate and host. */
        MANDATORY("mandatory"),
        /** Require TLS before TDS 8.0 starts and verify the server certificate and host. */
        STRICT("strict"),
        /** Encrypt without verifying the server certificate. */
        TRUST_SERVER_CERTIFICATE("trust-server-certificate"),
        /** Allow a plaintext session for a loopback fixture. */
        DISABLE("disable");

        final String wire;

        Encryption(String wire) { this.wire = wire; }

        static Encryption parse(String name) {
            for (Encryption mode : values()) if (mode.wire.equals(name)) return mode;
            throw new IllegalArgumentException("Invalid SQL Server encrypt setting");
        }
    }

    final String host;
    final int port;
    final String database;
    final String user;
    final Encryption encrypt;
    final Duration connectTimeout;
    final Duration statementTimeout;
    final int maxRows;
    final int maxResponseBytes;

    /**
     * Use port 1433, required TLS, ten-second connect and five-second statement timeouts, 1000 rows, and 1 MiB of row JSON.
     * @param host server DNS name or IP address
     * @param database SQL Server database name
     * @param user login role
     */
    public SqlServerConfig(String host, String database, String user) {
        this(host, 1433, database, user, Encryption.MANDATORY, Duration.ofSeconds(10), Duration.ofSeconds(5), 1000, 1 << 20);
    }

    /**
     * Construct explicit settings. Zero uses the manifest default for a numeric limit, port or timeout.
     * The host is a single DNS name or IP address. Plaintext requires a local host.
     *
     * @param host server DNS name or IP address
     * @param port TCP port number from 1 to 65535
     * @param database SQL Server database name
     * @param user login role
     * @param encrypt TLS policy
     * @param connectTimeout budget for connection setup and authentication
     * @param statementTimeout per-statement server timeout, at least one millisecond
     * @param maxRows maximum number of returned rows, up to 100,000
     * @param maxResponseBytes maximum encoded row bytes, up to 16 MiB
     * @throws IllegalArgumentException for invalid names, nonlocal plaintext, or out-of-range limits
     */
    public SqlServerConfig(String host, int port, String database, String user, Encryption encrypt,
            Duration connectTimeout, Duration statementTimeout, int maxRows, int maxResponseBytes) {
        this.host = checkedHost(host);
        this.port = port == 0 ? 1433 : port;
        this.database = checkedName(database);
        this.user = checkedName(user);
        this.encrypt = Objects.requireNonNull(encrypt);
        this.connectTimeout = connectTimeout.isZero() ? Duration.ofSeconds(10) : connectTimeout;
        this.statementTimeout = statementTimeout.isZero() ? Duration.ofSeconds(5) : statementTimeout;
        this.maxRows = maxRows == 0 ? 1000 : maxRows;
        this.maxResponseBytes = maxResponseBytes == 0 ? 1 << 20 : maxResponseBytes;
        if (this.port < 1 || this.port > 65535 || this.maxRows < 1 || this.maxRows > 100_000
                || this.maxResponseBytes < 1 || this.maxResponseBytes > 16 << 20
                || this.connectTimeout.isNegative() || this.connectTimeout.compareTo(Duration.ofMillis(Integer.MAX_VALUE)) > 0
                || this.statementTimeout.compareTo(Duration.ofMillis(1)) < 0
                || this.statementTimeout.compareTo(Duration.ofMillis(Integer.MAX_VALUE)) > 0) {
            throw new IllegalArgumentException("SQL Server port, timeout, or result limit is out of range");
        }
        if (encrypt == Encryption.DISABLE && !isLocal(this.host)) {
            throw new IllegalArgumentException("SQL Server plaintext requires loopback");
        }
        if (this.user.indexOf('\\') >= 0) {
            throw new IllegalArgumentException("SQL Server requires a SQL authentication user");
        }
    }

    static SqlServerConfig decode(JsonNode config) {
        String host = "", database = "", user = "";
        int port = 0, maxRows = 0, maxBytes = 0;
        Encryption mode = Encryption.MANDATORY;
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
                case "encrypt": mode = Encryption.parse(text(value)); break;
                case "connectTimeout": connect = duration(value); break;
                case "statementTimeout": statement = duration(value); break;
                case "maxRows": maxRows = integer(value); break;
                case "maxResponseBytes": maxBytes = integer(value); break;
                default: throw new IllegalArgumentException("Unknown SQL Server connection setting");
            }
        }
        return new SqlServerConfig(host, port, database, user, mode, connect, statement, maxRows, maxBytes);
    }

    static int timeoutMillis(Duration duration) {
        return Math.toIntExact((duration.toNanos() + 999_999) / 1_000_000);
    }

    static int timeoutSeconds(Duration duration) {
        return Math.toIntExact((duration.toNanos() + 999_999_999) / 1_000_000_000);
    }

    private static String checkedHost(String host) {
        checkedName(host);
        if (!host.equals(host.trim()) || host.matches(".*[ ,=;\\\\'\"/?&#\\[\\]@%{}].*")
                || host.indexOf(':') >= 0 && IpAddressLiterals.parse(host) == null) {
            throw new IllegalArgumentException("SQL Server host must name one server without a port or instance");
        }
        return host;
    }

    private static String checkedName(String name) {
        if (name == null || name.trim().isEmpty() || name.length() > 128 || name.chars().anyMatch(Character::isISOControl)) {
            throw new IllegalArgumentException("SQL Server connection names must be nonblank and contain no controls");
        }
        return name;
    }

    private static boolean isLocal(String host) {
        if (host.equals("localhost")) return true;
        byte[] ip = IpAddressLiterals.parse(host);
        if (ip == null) return false;
        if (ip.length == 4) return ip[0] == 127;
        return ip.length == 16 && ip[15] == 1 && java.util.Arrays.equals(
                java.util.Arrays.copyOf(ip, 15), new byte[15]);
    }

    private static long nonnegative(JsonNode value) {
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid SQL Server numeric setting");
        return value.longValue();
    }

    private static int integer(JsonNode value) {
        return Math.toIntExact(nonnegative(value));
    }

    private static Duration duration(JsonNode value) {
        return Duration.ofNanos(nonnegative(value));
    }

    private static String text(JsonNode value) {
        if (!value.isTextual()) throw new IllegalArgumentException("Invalid SQL Server text setting");
        return value.textValue();
    }
}
