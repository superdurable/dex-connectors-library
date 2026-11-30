// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Typed Dex Step factories for Spotify catalog and playlist queries. */
public final class SpotifySteps {
    private SpotifySteps() {}

    /** Concrete Step input for the getTrack result and its route. */
    public static final class GetTrackResult extends QueryResult<TrackSummary> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public GetTrackResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TrackSummary value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind getTrack to the supplied Spotify connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetTrackInput, TrackSummary, GetTrackResult> newGetTrackStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetTrackInput, TrackSummary> query,
                    ConnectionRef connection,
                    Function<I, GetTrackInput> mapInput) {
        if (!"spotify".equals(connection.getProvider()))
            throw new IllegalArgumentException("Spotify connection provider differs");
        return QueryStep.newConfig(
                stepType, inputType, annotations, query, connection, mapInput, GetTrackResult::new);
    }

    /** Concrete Step input for the searchTracks result and its route. */
    public static final class SearchTracksResult extends QueryResult<TrackSummaryPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public SearchTracksResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TrackSummaryPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind searchTracks to the supplied Spotify connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, SearchTracksInput, TrackSummaryPage, SearchTracksResult>
                    newSearchTracksStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchTracksInput, TrackSummaryPage> query,
                            ConnectionRef connection,
                            Function<I, SearchTracksInput> mapInput) {
        if (!"spotify".equals(connection.getProvider()))
            throw new IllegalArgumentException("Spotify connection provider differs");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                SearchTracksResult::new);
    }

    /** Concrete Step input for the getArtist result and its route. */
    public static final class GetArtistResult extends QueryResult<ArtistSummary> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public GetArtistResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ArtistSummary value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind getArtist to the supplied Spotify connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetArtistInput, ArtistSummary, GetArtistResult>
                    newGetArtistStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetArtistInput, ArtistSummary> query,
                            ConnectionRef connection,
                            Function<I, GetArtistInput> mapInput) {
        if (!"spotify".equals(connection.getProvider()))
            throw new IllegalArgumentException("Spotify connection provider differs");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                GetArtistResult::new);
    }

    /** Concrete Step input for the listArtistAlbums result and its route. */
    public static final class ListArtistAlbumsResult extends QueryResult<AlbumSummaryPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public ListArtistAlbumsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AlbumSummaryPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind listArtistAlbums to the supplied Spotify connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListArtistAlbumsInput, AlbumSummaryPage, ListArtistAlbumsResult>
                    newListArtistAlbumsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListArtistAlbumsInput, AlbumSummaryPage> query,
                            ConnectionRef connection,
                            Function<I, ListArtistAlbumsInput> mapInput) {
        if (!"spotify".equals(connection.getProvider()))
            throw new IllegalArgumentException("Spotify connection provider differs");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                ListArtistAlbumsResult::new);
    }

    /** Concrete Step input for the searchArtists result and its route. */
    public static final class SearchArtistsResult extends QueryResult<ArtistSummaryPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public SearchArtistsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ArtistSummaryPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind searchArtists to the supplied Spotify connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, SearchArtistsInput, ArtistSummaryPage, SearchArtistsResult>
                    newSearchArtistsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchArtistsInput, ArtistSummaryPage> query,
                            ConnectionRef connection,
                            Function<I, SearchArtistsInput> mapInput) {
        if (!"spotify".equals(connection.getProvider()))
            throw new IllegalArgumentException("Spotify connection provider differs");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                SearchArtistsResult::new);
    }

    /** Concrete Step input for the getAlbum result and its route. */
    public static final class GetAlbumResult extends QueryResult<AlbumSummary> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public GetAlbumResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AlbumSummary value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind getAlbum to the supplied Spotify connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetAlbumInput, AlbumSummary, GetAlbumResult> newGetAlbumStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetAlbumInput, AlbumSummary> query,
                    ConnectionRef connection,
                    Function<I, GetAlbumInput> mapInput) {
        if (!"spotify".equals(connection.getProvider()))
            throw new IllegalArgumentException("Spotify connection provider differs");
        return QueryStep.newConfig(
                stepType, inputType, annotations, query, connection, mapInput, GetAlbumResult::new);
    }

    /** Concrete Step input for the listAlbumTracks result and its route. */
    public static final class ListAlbumTracksResult extends QueryResult<AlbumTrackPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public ListAlbumTracksResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AlbumTrackPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind listAlbumTracks to the supplied Spotify connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListAlbumTracksInput, AlbumTrackPage, ListAlbumTracksResult>
                    newListAlbumTracksStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListAlbumTracksInput, AlbumTrackPage> query,
                            ConnectionRef connection,
                            Function<I, ListAlbumTracksInput> mapInput) {
        if (!"spotify".equals(connection.getProvider()))
            throw new IllegalArgumentException("Spotify connection provider differs");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                ListAlbumTracksResult::new);
    }

    /** Concrete Step input for the searchAlbums result and its route. */
    public static final class SearchAlbumsResult extends QueryResult<AlbumSummaryPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public SearchAlbumsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AlbumSummaryPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind searchAlbums to the supplied Spotify connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, SearchAlbumsInput, AlbumSummaryPage, SearchAlbumsResult>
                    newSearchAlbumsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchAlbumsInput, AlbumSummaryPage> query,
                            ConnectionRef connection,
                            Function<I, SearchAlbumsInput> mapInput) {
        if (!"spotify".equals(connection.getProvider()))
            throw new IllegalArgumentException("Spotify connection provider differs");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                SearchAlbumsResult::new);
    }

    /** Concrete Step input for the listUserPlaylists result and its route. */
    public static final class ListUserPlaylistsResult extends QueryResult<PlaylistSummaryPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public ListUserPlaylistsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PlaylistSummaryPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind listUserPlaylists to the supplied Spotify connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListUserPlaylistsInput, PlaylistSummaryPage, ListUserPlaylistsResult>
                    newListUserPlaylistsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListUserPlaylistsInput, PlaylistSummaryPage> query,
                            ConnectionRef connection,
                            Function<I, ListUserPlaylistsInput> mapInput) {
        if (!"spotify".equals(connection.getProvider()))
            throw new IllegalArgumentException("Spotify connection provider differs");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                ListUserPlaylistsResult::new);
    }

    /** Concrete Step input for the searchPlaylists result and its route. */
    public static final class SearchPlaylistsResult extends QueryResult<PlaylistSummaryPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public SearchPlaylistsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PlaylistSummaryPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind searchPlaylists to the supplied Spotify connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, SearchPlaylistsInput, PlaylistSummaryPage, SearchPlaylistsResult>
                    newSearchPlaylistsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchPlaylistsInput, PlaylistSummaryPage> query,
                            ConnectionRef connection,
                            Function<I, SearchPlaylistsInput> mapInput) {
        if (!"spotify".equals(connection.getProvider()))
            throw new IllegalArgumentException("Spotify connection provider differs");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                SearchPlaylistsResult::new);
    }

    /** Concrete Step input for the getPlaylist result and its route. */
    public static final class GetPlaylistResult extends QueryResult<PlaylistSummary> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public GetPlaylistResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PlaylistSummary value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind getPlaylist to the supplied Spotify connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetPlaylistInput, PlaylistSummary, GetPlaylistResult>
                    newGetPlaylistStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetPlaylistInput, PlaylistSummary> query,
                            ConnectionRef connection,
                            Function<I, GetPlaylistInput> mapInput) {
        if (!"spotify".equals(connection.getProvider()))
            throw new IllegalArgumentException("Spotify connection provider differs");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                GetPlaylistResult::new);
    }

    /** Concrete Step input for the listPlaylistTracks result and its route. */
    public static final class ListPlaylistTracksResult extends QueryResult<PlaylistTrackPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public ListPlaylistTracksResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PlaylistTrackPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind listPlaylistTracks to the supplied Spotify connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListPlaylistTracksInput, PlaylistTrackPage, ListPlaylistTracksResult>
                    newListPlaylistTracksStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListPlaylistTracksInput, PlaylistTrackPage> query,
                            ConnectionRef connection,
                            Function<I, ListPlaylistTracksInput> mapInput) {
        if (!"spotify".equals(connection.getProvider()))
            throw new IllegalArgumentException("Spotify connection provider differs");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                ListPlaylistTracksResult::new);
    }
}
