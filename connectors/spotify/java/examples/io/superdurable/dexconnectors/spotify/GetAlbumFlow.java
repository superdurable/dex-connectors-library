// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.spotify.GetAlbumFlow.Request;
import io.superdurable.dexconnectors.spotify.SpotifySteps.GetAlbumResult;

/** Read Spotify getAlbum once using the named project connection. */
public final class GetAlbumFlow implements Flow<Request> {
    /** Input for this catalog or playlist read. */
    public static final class Request {
        /** AlbumID is the 22-character ID from a Spotify album URL. */
        public String albumId;

        /**
         * Market is an optional two-letter ISO country code; blank uses the authorized user's
         * country.
         */
        public String market;
    }

    private final QueryStep<Request, GetAlbumInput, AlbumSummary, GetAlbumResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public GetAlbumFlow(Query<GetAlbumInput, AlbumSummary> operation) {
        read =
                new QueryStep<Request, GetAlbumInput, AlbumSummary, GetAlbumResult>(
                        SpotifySteps.newGetAlbumStep(
                                        "GetAlbum",
                                        Request.class,
                                        new StepAnnotations(
                                                "spotify", "Spotify", "Read Spotify getAlbum."),
                                        operation,
                                        new ConnectionRef("spotify", "spotify-playlist-reader"),
                                        input -> new GetAlbumInput(input.albumId, input.market))
                                .branch("found", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSpotifyGetAlbum";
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
    // dex:explanation text:"Return the Spotify getAlbum result."
    public static final class ReturnResult implements Step<GetAlbumResult> {
        @Override
        public Class<GetAlbumResult> getInputType() {
            return GetAlbumResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetAlbumResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
