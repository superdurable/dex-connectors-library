// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pingcap;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ProjectInfo is one TiDB Cloud project accessible to the API key. */
public final class ProjectInfo {
    /** ID is the stable project identifier. */
    public final String id;

    /** OrgID is the owning organization identifier. */
    public final String orgId;

    /** Name is the project display name. */
    public final String name;

    /** ClusterCount is the number of clusters in the project. */
    public final long clusterCount;

    /** UserCount is the number of project users. */
    public final long userCount;

    /** CreateTimestamp is the provider timestamp string. */
    public final String createTimestamp;

    /** Type is the provider project type when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    @JsonProperty("type")
    public final String projectType;

    /**
     * Restore the declared fields from Dex.
     *
     * @param id ID is the stable project identifier.
     * @param orgId OrgID is the owning organization identifier.
     * @param name Name is the project display name.
     * @param clusterCount ClusterCount is the number of clusters in the project.
     * @param userCount UserCount is the number of project users.
     * @param createTimestamp CreateTimestamp is the provider timestamp string.
     * @param projectType Type is the provider project type when supplied.
     */
    @JsonCreator
    public ProjectInfo(
            @JsonProperty("id") String id,
            @JsonProperty("orgId") String orgId,
            @JsonProperty("name") String name,
            @JsonProperty("clusterCount") long clusterCount,
            @JsonProperty("userCount") long userCount,
            @JsonProperty("createTimestamp") String createTimestamp,
            @JsonProperty("type") String projectType) {
        this.id = id;
        this.orgId = orgId;
        this.name = name;
        this.clusterCount = clusterCount;
        this.userCount = userCount;
        this.createTimestamp = createTimestamp;
        this.projectType = projectType;
    }
}
