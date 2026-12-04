// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.spotify.ListAlbumTracksFlow.Request;
import io.superdurable.dexconnectors.spotify.SpotifySteps.ListAlbumTracksResult;

/** Read Spotify listAlbumTracks once using the named project connection. */
public final class ListAlbumTracksFlow implements Flow<Request> {
    /** Input for this catalog or playlist read. */
    public static final class Request {
        /** AlbumID is the 22-character Spotify album identifier. */
        public String albumId;

        /** Market is an optional two-letter ISO country code. */
        public String market;

        /** Limit is 1 through 50; zero uses 20 tracks. */
        public long limit;

        /** Offset is the zero-based start of the page. */
        public long offset;
    }

    private final QueryStep<Request, ListAlbumTracksInput, AlbumTrackPage, ListAlbumTracksResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListAlbumTracksFlow(Query<ListAlbumTracksInput, AlbumTrackPage> operation) {
        read =
                new QueryStep<Request, ListAlbumTracksInput, AlbumTrackPage, ListAlbumTracksResult>(
                        SpotifySteps.newListAlbumTracksStep(
                                        "ListAlbumTracks",
                                        Request.class,
                                        new StepAnnotations(
                                                "spotify",
                                                "Spotify",
                                                "Read Spotify listAlbumTracks."),
                                        operation,
                                        new ConnectionRef("spotify", "spotify-playlist-reader"),
                                        input ->
                                                new ListAlbumTracksInput(
                                                        input.albumId,
                                                        input.market,
                                                        input.limit,
                                                        input.offset))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSpotifyListAlbumTracks";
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
    // dex:explanation text:"Return the Spotify listAlbumTracks result."
    public static final class ReturnResult implements Step<ListAlbumTracksResult> {
        @Override
        public Class<ListAlbumTracksResult> getInputType() {
            return ListAlbumTracksResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListAlbumTracksResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
