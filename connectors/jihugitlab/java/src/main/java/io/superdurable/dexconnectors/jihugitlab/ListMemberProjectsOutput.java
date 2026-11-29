// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jihugitlab;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** One page of member projects and the next page number. */
public final class ListMemberProjectsOutput {
    /** projects are the returned member projects in provider order. */
    public final List<MemberProject> projects;

    /** nextPage is the next one-based page number, or zero if the page is terminal. */
    public final long nextPage;

    /** Restore ListMemberProjectsOutput from Dex wire fields. */
    @JsonCreator
    public ListMemberProjectsOutput(
            @JsonProperty("projects") List<MemberProject> projects,
            @JsonProperty("nextPage") long nextPage) {
        this.projects = projects;
        this.nextPage = nextPage;
    }

    /** Public metadata for one member project. */
    public static final class MemberProject {
        /** id is the project ID. */
        public final long id;

        /** name is the project name. */
        public final String name;

        /** path is the project path with namespace. */
        public final String path;

        /** Restore MemberProject from Dex wire fields. */
        @JsonCreator
        public MemberProject(
                @JsonProperty("id") long id,
                @JsonProperty("name") String name,
                @JsonProperty("path") String path) {
            this.id = id;
            this.name = name == null ? "" : name;
            this.path = path == null ? "" : path;
        }
    }
}
