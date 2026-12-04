// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.spotify.GetTrackFlow.Request;
import io.superdurable.dexconnectors.spotify.SpotifySteps.GetTrackResult;

/** Read Spotify getTrack once using the named project connection. */
public final class GetTrackFlow implements Flow<Request> {
    /** Input for this catalog or playlist read. */
    public static final class Request {
        /** TrackID is the 22-character ID from a Spotify track URL. */
        public String trackId;

        /** Market is an optional two-letter ISO country code. */
        public String market;
    }

    private final QueryStep<Request, GetTrackInput, TrackSummary, GetTrackResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public GetTrackFlow(Query<GetTrackInput, TrackSummary> operation) {
        read =
                new QueryStep<Request, GetTrackInput, TrackSummary, GetTrackResult>(
                        SpotifySteps.newGetTrackStep(
                                        "GetTrack",
                                        Request.class,
                                        new StepAnnotations(
                                                "spotify", "Spotify", "Read Spotify getTrack."),
                                        operation,
                                        new ConnectionRef("spotify", "spotify-playlist-reader"),
                                        input -> new GetTrackInput(input.trackId, input.market))
                                .branch("found", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSpotifyGetTrack";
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
    // dex:explanation text:"Return the Spotify getTrack result."
    public static final class ReturnResult implements Step<GetTrackResult> {
        @Override
        public Class<GetTrackResult> getInputType() {
            return GetTrackResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTrackResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
