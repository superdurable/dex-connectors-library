// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.spotify.GetArtistFlow.Request;
import io.superdurable.dexconnectors.spotify.SpotifySteps.GetArtistResult;

/** Read Spotify getArtist once using the named project connection. */
public final class GetArtistFlow implements Flow<Request> {
    /** Input for this catalog or playlist read. */
    public static final class Request {
        /** ArtistID is the 22-character ID from a Spotify artist URL. */
        public String artistId;
    }

    private final QueryStep<Request, GetArtistInput, ArtistSummary, GetArtistResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public GetArtistFlow(Query<GetArtistInput, ArtistSummary> operation) {
        read =
                new QueryStep<Request, GetArtistInput, ArtistSummary, GetArtistResult>(
                        SpotifySteps.newGetArtistStep(
                                        "GetArtist",
                                        Request.class,
                                        new StepAnnotations(
                                                "spotify", "Spotify", "Read Spotify getArtist."),
                                        operation,
                                        new ConnectionRef("spotify", "spotify-playlist-reader"),
                                        input -> new GetArtistInput(input.artistId))
                                .branch("found", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSpotifyGetArtist";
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
    // dex:explanation text:"Return the Spotify getArtist result."
    public static final class ReturnResult implements Step<GetArtistResult> {
        @Override
        public Class<GetArtistResult> getInputType() {
            return GetArtistResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetArtistResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
