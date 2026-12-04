// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.spotify.ListPlaylistTracksFlow.Request;
import io.superdurable.dexconnectors.spotify.SpotifySteps.ListPlaylistTracksResult;

/** Read Spotify listPlaylistTracks once using the named project connection. */
public final class ListPlaylistTracksFlow implements Flow<Request> {
    /** Input for this catalog or playlist read. */
    public static final class Request {
        /** PlaylistID is the 22-character Spotify playlist identifier. */
        public String playlistId;

        /**
         * Market is an optional ISO 3166-1 alpha-2 country code. Spotify prefers the authorized
         * user's country.
         */
        public String market;

        /** Limit is 1 through 50. Zero selects Spotify's default page size of 20. */
        public long limit;

        /** Offset is the zero-based playlist item offset. */
        public long offset;
    }

    private final QueryStep<
                    Request, ListPlaylistTracksInput, PlaylistTrackPage, ListPlaylistTracksResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListPlaylistTracksFlow(Query<ListPlaylistTracksInput, PlaylistTrackPage> operation) {
        read =
                new QueryStep<
                        Request,
                        ListPlaylistTracksInput,
                        PlaylistTrackPage,
                        ListPlaylistTracksResult>(
                        SpotifySteps.newListPlaylistTracksStep(
                                        "ListPlaylistTracks",
                                        Request.class,
                                        new StepAnnotations(
                                                "spotify",
                                                "Spotify",
                                                "Read Spotify listPlaylistTracks."),
                                        operation,
                                        new ConnectionRef("spotify", "spotify-playlist-reader"),
                                        input ->
                                                new ListPlaylistTracksInput(
                                                        input.playlistId,
                                                        input.market,
                                                        input.limit,
                                                        input.offset))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSpotifyListPlaylistTracks";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:spotify group-label:"Spotify"
    // dex:explanation text:"Return the Spotify listPlaylistTracks result."
    public static final class ReturnResult implements Step<ListPlaylistTracksResult> {
        @Override
        public Class<ListPlaylistTracksResult> getInputType() {
            return ListPlaylistTracksResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListPlaylistTracksResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
