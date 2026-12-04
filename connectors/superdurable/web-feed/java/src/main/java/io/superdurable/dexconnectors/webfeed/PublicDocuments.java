// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import okhttp3.*;

import java.io.*;
import java.net.*;
import java.time.*;
import java.util.*;
import java.util.concurrent.TimeUnit;
import java.util.zip.GZIPInputStream;

import javax.net.SocketFactory;
import javax.net.ssl.SSLPeerUnverifiedException;

/** All network reads use public DNS answers, a fresh connection and a bounded response stream. */
final class PublicDocuments {
    static final String FEED =
            "application/feed+json, application/atom+xml, application/rss+xml,"
                    + " application/rdf+xml;q=0.9, application/xml;q=0.8, text/xml;q=0.8,"
                    + " application/json;q=0.7, */*;q=0.5";
    static final String SITEMAP =
            "application/xml, text/xml;q=0.9, application/gzip;q=0.8, */*;q=0.5";
    static final String HEAD = "text/html, application/xhtml+xml;q=0.9, */*;q=0.1";
    static final String PAGE =
            "text/html, application/xhtml+xml;q=0.9, text/plain;q=0.8, */*;q=0.1";

    interface Transport {
        Response fetch(Request request) throws IOException;
    }

    static Transport transport(Duration timeout) {
        OkHttpClient client =
                new OkHttpClient.Builder()
                        .proxy(Proxy.NO_PROXY)
                        .socketFactory(new DirectSocketFactory())
                        .followRedirects(false)
                        .followSslRedirects(false)
                        .retryOnConnectionFailure(false)
                        .connectionPool(new ConnectionPool(0, 1, TimeUnit.SECONDS))
                        .callTimeout(timeout)
                        .dns(
                                host -> {
                                    List<InetAddress> addresses =
                                            Arrays.asList(InetAddress.getAllByName(host));
                                    for (InetAddress address : addresses)
                                        checkAddress(address.getHostAddress());
                                    return addresses;
                                })
                        .addNetworkInterceptor(
                                chain -> {
                                    Response result = chain.proceed(chain.request());
                                    // Prevent OkHttp from following HTTP 408, 421 or 503
                                    // internally.
                                    int status = result.code();
                                    if (status == 408 || status == 421 || status == 503)
                                        return result.newBuilder()
                                                .code(299)
                                                .request(
                                                        result.request()
                                                                .newBuilder()
                                                                .tag(
                                                                        OriginalStatus.class,
                                                                        new OriginalStatus(status))
                                                                .build())
                                                .build();
                                    return result;
                                })
                        .build();
        return request -> {
            Response result = client.newCall(request).execute();
            OriginalStatus status =
                    result.networkResponse() == null
                            ? null
                            : result.networkResponse().request().tag(OriginalStatus.class);
            return status == null ? result : result.newBuilder().code(status.value).build();
        };
    }

    private static final class DirectSocketFactory extends SocketFactory {
        @Override
        public Socket createSocket() {
            return new Socket(Proxy.NO_PROXY);
        }

        @Override
        public Socket createSocket(final String host, final int port) throws IOException {
            final Socket socket = createSocket();
            socket.connect(new InetSocketAddress(host, port));
            return socket;
        }

        @Override
        public Socket createSocket(
                final String host, final int port, final InetAddress localHost, final int localPort)
                throws IOException {
            final Socket socket = createSocket();
            socket.bind(new InetSocketAddress(localHost, localPort));
            socket.connect(new InetSocketAddress(host, port));
            return socket;
        }

        @Override
        public Socket createSocket(final InetAddress host, final int port) throws IOException {
            final Socket socket = createSocket();
            socket.connect(new InetSocketAddress(host, port));
            return socket;
        }

        @Override
        public Socket createSocket(
                final InetAddress address,
                final int port,
                final InetAddress localAddress,
                final int localPort)
                throws IOException {
            final Socket socket = createSocket();
            socket.bind(new InetSocketAddress(localAddress, localPort));
            socket.connect(new InetSocketAddress(address, port));
            return socket;
        }
    }

    private static final class OriginalStatus {
        final int value;

        OriginalStatus(int value) {
            this.value = value;
        }
    }

    private static void checkAddress(String address) {
        String reason =
                ProviderHttp.addressRefusalReason(address, "https", AddressPolicy.PUBLIC_HTTPS);
        if (!reason.isEmpty()) throw new AddressRefusalException(reason);
    }

    static final class Failure extends IOException {
        final String branch;
        final FailureKind kind;
        final Duration delay;

        Failure(String branch, FailureKind kind, String message, Duration delay) {
            super(message);
            this.branch = branch;
            this.kind = kind;
            this.delay = delay;
        }

        Failure(String branch, FailureKind kind, String message) {
            this(branch, kind, message, Duration.ZERO);
        }
    }

    static Failure invalid(String message) {
        return new Failure("invalidResponse", FailureKind.PROTOCOL, message);
    }

    static Failure defect(String message) {
        return new Failure("defect", FailureKind.VALIDATION, message);
    }

    static Failure transportFailure(IOException error) {
        for (Throwable cause = error; cause != null; cause = cause.getCause()) {
            if (cause instanceof UnknownHostException
                    || cause instanceof SSLPeerUnverifiedException
                    || cause instanceof java.security.cert.CertificateException)
                return new Failure(
                        "unreachable",
                        FailureKind.TRANSPORT,
                        "The host does not exist or its certificate failed verification");
        }
        return new Failure(
                "retry",
                FailureKind.TRANSPORT,
                "The request failed before a complete response arrived");
    }

    static boolean headerSafe(String value, int limit) {
        if (value == null || value.length() > limit) return false;
        for (int i = 0; i < value.length(); i++)
            if (value.charAt(i) < 32 || value.charAt(i) > 126) return false;
        return true;
    }

    static URI target(String text) throws Failure {
        try {
            String value = text == null ? "" : text.trim();
            if (value.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 2048)
                throw new IllegalArgumentException();
            URI uri = URI.create(value);
            String scheme = uri.getScheme();
            if (!("https".equalsIgnoreCase(scheme) || "http".equalsIgnoreCase(scheme))
                    || uri.getHost() == null
                    || uri.getRawUserInfo() != null) throw new IllegalArgumentException();
            boolean upgrade = "http".equalsIgnoreCase(scheme);
            if (upgrade && uri.getPort() != -1 && uri.getPort() != 80)
                throw new IllegalArgumentException();
            String authority =
                    upgrade && uri.getPort() == 80 ? uri.getHost() : uri.getRawAuthority();
            return URI.create(
                    "https://"
                            + authority
                            + uri.getRawPath()
                            + (uri.getRawQuery() == null ? "" : "?" + uri.getRawQuery()));
        } catch (IllegalArgumentException e) {
            throw defect("Expected an absolute public HTTP or HTTPS URL without user information");
        }
    }

    static final class Document {
        final URI url;
        final int status;
        final String etag, modified, media, charset;
        final byte[] bytes;
        final boolean truncated;

        Document(
                URI url,
                int status,
                String etag,
                String modified,
                String media,
                String charset,
                byte[] bytes,
                boolean truncated) {
            this.url = url;
            this.status = status;
            this.etag = etag;
            this.modified = modified;
            this.media = media;
            this.charset = charset;
            this.bytes = bytes;
            this.truncated = truncated;
        }
    }

    private static byte[] bounded(InputStream input, int limit) throws IOException {
        ByteArrayOutputStream out = new ByteArrayOutputStream(Math.min(8192, limit));
        byte[] buffer = new byte[8192];
        int n;
        while (out.size() < limit
                && (n = input.read(buffer, 0, Math.min(buffer.length, limit - out.size()))) != -1)
            out.write(buffer, 0, n);
        return out.toByteArray();
    }

    static Document fetch(
            Transport transport,
            WebFeedClient.Config config,
            Clock clock,
            URI url,
            String accept,
            String etag,
            String modified)
            throws IOException {
        if (!headerSafe(etag, 1024) || !headerSafe(modified, 1024))
            throw defect("Validators must contain at most 1024 printable ASCII characters");
        for (int hop = 0; hop <= 5; hop++) {
            String literal = url.getHost().replace("[", "").replace("]", "");
            String reason =
                    ProviderHttp.addressRefusalReason(literal, "https", AddressPolicy.PUBLIC_HTTPS);
            if (!reason.isEmpty() && !"resolved address is invalid".equals(reason))
                throw new AddressRefusalException(reason);
            Request.Builder builder =
                    new Request.Builder()
                            .url(url.toString())
                            .header("Accept", accept)
                            .header("User-Agent", config.userAgent);
            if (!etag.isEmpty()) builder.header("If-None-Match", etag);
            if (!modified.isEmpty()) builder.header("If-Modified-Since", modified);
            try (Response response = transport.fetch(builder.build())) {
                int status = response.code();
                if (status == 301
                        || status == 302
                        || status == 303
                        || status == 307
                        || status == 308) {
                    String location = response.header("Location", "");
                    if (hop == 5 || location.trim().isEmpty() || location.length() > 2048)
                        throw invalid("The redirect exceeds its limit or has no usable location");
                    try {
                        url = target(url.resolve(location.trim()).toString());
                    } catch (Failure | IllegalArgumentException e) {
                        throw invalid("The redirect names no usable HTTP or HTTPS URL");
                    }
                    continue;
                }
                String newTag = response.header("ETag", ""),
                        newModified = response.header("Last-Modified", "");
                if (!headerSafe(newTag, 1024)) newTag = "";
                if (!headerSafe(newModified, 1024)) newModified = "";
                if (status == 304) {
                    if (etag.isEmpty() && modified.isEmpty())
                        throw invalid("The site answered 304 to a request without validators");
                    return new Document(
                            url,
                            status,
                            newTag.isEmpty() ? etag : newTag,
                            newModified.isEmpty() ? modified : newModified,
                            "",
                            "",
                            new byte[0],
                            false);
                }
                String message = "The site answered HTTP " + status;
                if (status == 404 || status == 410)
                    throw new Failure("notFound", FailureKind.NOT_FOUND, message);
                if (status == 408
                        || status == 425
                        || status == 429
                        || (status >= 500 && status <= 599))
                    throw new Failure(
                            "retry",
                            status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                            message,
                            ProviderHttp.parseRetryAfter(
                                    response.header("Retry-After", ""), clock.instant()));
                if (status >= 400)
                    throw new Failure("providerRejected", FailureKind.PROVIDER_REJECTION, message);
                if (status < 200 || status >= 300 || status == 204) throw invalid(message);
                String type = response.header("Content-Type", "");
                MediaType parsed = MediaType.parse(type);
                String media =
                        parsed == null
                                ? (type.isEmpty() ? "" : "invalid")
                                : parsed.type() + "/" + parsed.subtype();
                if (!accepts(accept, media))
                    throw invalid("The document media type is unsupported");
                int limit = HEAD.equals(accept) ? config.maxPageBytes : config.maxDocumentBytes;
                byte[] bytes = bounded(response.body().byteStream(), limit + 1);
                if (bytes.length <= limit
                        && (FEED.equals(accept) || SITEMAP.equals(accept))
                        && bytes.length >= 2
                        && bytes[0] == (byte) 0x1f
                        && bytes[1] == (byte) 0x8b) {
                    try (GZIPInputStream zipped =
                            new GZIPInputStream(new ByteArrayInputStream(bytes))) {
                        bytes = bounded(zipped, limit + 1);
                    } catch (IOException error) {
                        throw invalid("The gzip-compressed body is malformed");
                    }
                }
                boolean truncated = bytes.length > limit;
                if (truncated && !HEAD.equals(accept))
                    throw new Failure(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "The response exceeds its configured size limit");
                String charset = parsed == null ? null : parsed.parameter("charset");
                return new Document(
                        url,
                        status,
                        newTag,
                        newModified,
                        media,
                        charset,
                        truncated ? Arrays.copyOf(bytes, limit) : bytes,
                        truncated);
            }
        }
        throw invalid("Too many redirects");
    }

    private static boolean accepts(String accept, String media) {
        if (media.isEmpty()) return true;
        if (HEAD.equals(accept) || PAGE.equals(accept))
            return media.equals("text/html")
                    || media.equals("application/xhtml+xml")
                    || (PAGE.equals(accept) && media.equals("text/plain"));
        if (media.startsWith("text/"))
            return !media.equals("text/css") && !media.equals("text/javascript");
        return media.equals("application/xml")
                || media.equals("application/octet-stream")
                || media.equals("application/gzip")
                || media.equals("application/x-gzip")
                || media.startsWith("application/")
                        && (media.endsWith("+xml")
                                || FEED.equals(accept)
                                        && (media.equals("application/json")
                                                || media.endsWith("+json")));
    }
}
