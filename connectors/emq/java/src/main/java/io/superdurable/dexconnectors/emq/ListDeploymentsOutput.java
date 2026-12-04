// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.emq;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** Deployments accessible to the authorized Platform API key. */
public final class ListDeploymentsOutput {
    /** Metadata records in provider order. */
    public final List<Deployment> deployments;

    /** Restore the scoped list returned by the operation. */
    @JsonCreator
    public ListDeploymentsOutput(@JsonProperty("deployments") List<Deployment> deployments) {
        this.deployments = deployments;
    }

    /** Public metadata and capacity of a deployment. */
    public static final class Deployment {
        /** Provider-assigned deployment ID. */
        public final String deploymentId;

        /** Deployment name shown in the console. */
        public final String deploymentName;

        /** Deployment plan type. */
        public final String deploymentType;

        /** Containing project name. */
        public final String projectName;

        /** Provider region label. */
        public final String region;

        /** Deployment lifecycle state. */
        public final String status;

        /** EMQX version label. */
        public final String version;

        /** Cloud platform label. */
        public final String platform;

        /** Connection capacity. */
        public final long connections;

        /** Transactions per second capacity. */
        public final long tps;

        /** Provider creation time string. */
        public final String createdAt;

        /** Restore a deployment from its Dex representation. */
        @JsonCreator
        public Deployment(
                @JsonProperty("deploymentId") String deploymentId,
                @JsonProperty("deploymentName") String deploymentName,
                @JsonProperty("deploymentType") String deploymentType,
                @JsonProperty("projectName") String projectName,
                @JsonProperty("region") String region,
                @JsonProperty("status") String status,
                @JsonProperty("version") String version,
                @JsonProperty("platform") String platform,
                @JsonProperty("connections") long connections,
                @JsonProperty("tps") long tps,
                @JsonProperty("createdAt") String createdAt) {
            this.deploymentId = deploymentId;
            this.deploymentName = deploymentName;
            this.deploymentType = deploymentType;
            this.projectName = projectName;
            this.region = region;
            this.status = status;
            this.version = version;
            this.platform = platform;
            this.connections = connections;
            this.tps = tps;
            this.createdAt = createdAt;
        }
    }
}
