// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.spotify.GetPlaylistFlow.Request;
import io.superdurable.dexconnectors.spotify.SpotifySteps.GetPlaylistResult;

/** Read Spotify getPlaylist once using the named project connection. */
public final class GetPlaylistFlow implements Flow<Request> {
    /** Input for this catalog or playlist read. */
    public static final class Request {
        /**
         * PlaylistID is the 22-character Spotify playlist identifier from a Spotify playlist URL.
         */
        public String playlistId;
    }

    private final QueryStep<Request, GetPlaylistInput, PlaylistSummary, GetPlaylistResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public GetPlaylistFlow(Query<GetPlaylistInput, PlaylistSummary> operation) {
        read =
                new QueryStep<Request, GetPlaylistInput, PlaylistSummary, GetPlaylistResult>(
                        SpotifySteps.newGetPlaylistStep(
                                        "GetPlaylist",
                                        Request.class,
                                        new StepAnnotations(
                                                "spotify", "Spotify", "Read Spotify getPlaylist."),
                                        operation,
                                        new ConnectionRef("spotify", "spotify-playlist-reader"),
                                        input -> new GetPlaylistInput(input.playlistId))
                                .branch("found", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSpotifyGetPlaylist";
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
    // dex:explanation text:"Return the Spotify getPlaylist result."
    public static final class ReturnResult implements Step<GetPlaylistResult> {
        @Override
        public Class<GetPlaylistResult> getInputType() {
            return GetPlaylistResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetPlaylistResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
