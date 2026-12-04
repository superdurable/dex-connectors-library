// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.examples;

import io.superdurable.dexconnectors.sdk.projectconfig.*;

import software.amazon.awssdk.core.ResponseInputStream;
import software.amazon.awssdk.core.exception.SdkClientException;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.retries.StandardRetryStrategy;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.S3ClientBuilder;
import software.amazon.awssdk.services.s3.model.*;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.net.URI;
import java.util.Map;

/** Owns the versioned project storage client for a Java example Worker's lifetime. */
public final class HostedProjectStorage implements S3ObjectClient, AutoCloseable {
    private final S3Client client;
    private final Map<String, String> environment;

    private HostedProjectStorage(S3Client client, Map<String, String> environment) {
        this.environment =
                java.util.Collections.unmodifiableMap(new java.util.HashMap<>(environment));
        this.client = client;
    }

    /** Open the Worker's AWS client using its standard credential and region providers. */
    public static HostedProjectStorage open(Map<String, String> environment) {
        return open(environment, S3Client.builder());
    }

    static HostedProjectStorage open(Map<String, String> environment, S3ClientBuilder builder) {
        builder.overrideConfiguration(config ->
                config.retryStrategy(StandardRetryStrategy.builder().maxAttempts(1).build()));
        String endpoint = environment.getOrDefault("DEX_PROJECT_STORAGE_ENDPOINT", "");
        if (!endpoint.isEmpty()) {
            if (!"true".equals(environment.get("DEX_PROJECT_ALLOW_LOCAL_STORAGE"))) {
                throw new IllegalArgumentException("Custom project storage requires local opt-in");
            }
            builder.endpointOverride(URI.create(endpoint)).forcePathStyle(true);
        }
        return new HostedProjectStorage(builder.build(), environment);
    }

    /** Load the pinned hosted snapshot and bind the store used for calls and token rotation. */
    public LoadedProject load() throws IOException {
        return ProjectConfigurationLoader.loadFromEnvironment(environment, this);
    }

    @Override
    public String getBucketVersioning(String bucket) throws IOException {
        try {
            return client.getBucketVersioning(request -> request.bucket(bucket)).statusAsString();
        } catch (S3Exception error) {
            throw new S3RequestException(error.statusCode());
        } catch (SdkClientException error) {
            throw new IOException("Project storage version check failed");
        }
    }

    @Override
    public GetResponse getObject(String bucket, String key, String versionId, int maximumBytes)
            throws IOException {
        GetObjectRequest.Builder request = GetObjectRequest.builder().bucket(bucket).key(key);
        if (!versionId.isEmpty()) request.versionId(versionId);
        try (ResponseInputStream<GetObjectResponse> stream = client.getObject(request.build())) {
            GetObjectResponse response = stream.response();
            ByteArrayOutputStream body = new ByteArrayOutputStream();
            byte[] buffer = new byte[8192];
            while (body.size() < maximumBytes) {
                int count =
                        stream.read(buffer, 0, Math.min(buffer.length, maximumBytes - body.size()));
                if (count < 0) break;
                body.write(buffer, 0, count);
            }
            if (body.size() == maximumBytes) stream.abort();
            return new GetResponse(
                    response.versionId(),
                    response.eTag(),
                    response.serverSideEncryptionAsString(),
                    response.ssekmsKeyId(),
                    body.toByteArray());
        } catch (S3Exception error) {
            throw new S3RequestException(error.statusCode());
        } catch (SdkClientException error) {
            throw new IOException("Project storage read failed");
        }
    }

    @Override
    public PutResponse putObject(PutRequest input) throws IOException {
        PutObjectRequest.Builder request =
                PutObjectRequest.builder()
                        .bucket(input.getBucket())
                        .key(input.getKey())
                        .contentType("application/json");
        if (!input.getIfMatch().isEmpty()) request.ifMatch(input.getIfMatch());
        if (!input.getIfNoneMatch().isEmpty()) request.ifNoneMatch(input.getIfNoneMatch());
        if (!input.getKmsKeyId().isEmpty())
            request.serverSideEncryption(ServerSideEncryption.AWS_KMS)
                    .ssekmsKeyId(input.getKmsKeyId());
        try {
            PutObjectResponse response =
                    client.putObject(request.build(), RequestBody.fromBytes(input.getBody()));
            return new PutResponse(response.versionId(), response.eTag());
        } catch (S3Exception error) {
            throw new S3RequestException(error.statusCode());
        } catch (SdkClientException error) {
            throw new IOException("Project storage write failed");
        }
    }

    @Override
    public void close() {
        client.close();
    }
}
