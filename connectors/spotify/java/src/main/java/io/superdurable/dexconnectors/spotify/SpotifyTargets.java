// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;

import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.Pattern;

final class SpotifyTargets {
    private static final Pattern SPACE =
            Pattern.compile("^\\p{IsWhite_Space}+|\\p{IsWhite_Space}+$");
    private static final Pattern ID = Pattern.compile("[a-zA-Z0-9]{22}");

    private SpotifyTargets() {}

    static String id(String id) {
        if (id == null || !ID.matcher(id).matches())
            throw new IllegalArgumentException("Invalid Spotify resource ID");
        return id;
    }

    private static String trim(String value) {
        return SPACE.matcher(value).replaceAll("");
    }

    private static Map<String, List<String>> market(String value) {
        Map<String, List<String>> query = new HashMap<>();
        StringBuilder upper = new StringBuilder();
        trim(value).codePoints().map(Character::toUpperCase).forEach(upper::appendCodePoint);
        if (upper.length() > 0) {
            if (!upper.toString().matches("[A-Z]{2}"))
                throw new IllegalArgumentException("Invalid Spotify market");
            query.put("market", Collections.singletonList(upper.toString()));
        }
        return query;
    }

    private static Map<String, List<String>> page(
            String market, long limit, long offset, int maximum) {
        if (limit < 0 || limit > maximum || offset < 0 || offset > Integer.MAX_VALUE)
            throw new IllegalArgumentException("Invalid Spotify page");
        Map<String, List<String>> query = market(market);
        query.put(
                "limit",
                Collections.singletonList(
                        Long.toString(limit == 0 ? Math.min(20, maximum) : limit)));
        query.put("offset", Collections.singletonList(Long.toString(offset)));
        return query;
    }

    private static String search(
            String resource, String text, String market, long limit, long offset) {
        String queryText = trim(text);
        if (queryText.isEmpty()
                || queryText.getBytes(StandardCharsets.UTF_8).length > 256
                || queryText
                        .codePoints()
                        .anyMatch(c -> Character.isISOControl(c) || (c >= 0xd800 && c <= 0xdfff)))
            throw new IllegalArgumentException("Invalid Spotify search");
        Map<String, List<String>> query = page(market, limit, offset, 10);
        query.put("q", Collections.singletonList(queryText));
        query.put("type", Collections.singletonList(resource));
        return target("/search", query);
    }

    private static String target(String path, Map<String, List<String>> query) {
        return query.isEmpty() ? path : path + "?" + ProviderHttp.encodeQueryValues(query);
    }

    static String getArtist(GetArtistInput input) {
        return "/artists/" + id(input.artistId);
    }

    static String searchArtists(SearchArtistsInput input) {
        return search("artist", input.query, input.market, input.limit, input.offset);
    }

    static String getAlbum(GetAlbumInput input) {
        return target("/albums/" + id(input.albumId), market(input.market));
    }

    static String searchAlbums(SearchAlbumsInput input) {
        return search("album", input.query, input.market, input.limit, input.offset);
    }

    static String getTrack(GetTrackInput input) {
        return target("/tracks/" + id(input.trackId), market(input.market));
    }

    static String searchTracks(SearchTracksInput input) {
        return search("track", input.query, input.market, input.limit, input.offset);
    }

    static String getPlaylist(GetPlaylistInput input) {
        return "/playlists/" + id(input.playlistId);
    }

    static String searchPlaylists(SearchPlaylistsInput input) {
        return search("playlist", input.query, input.market, input.limit, input.offset);
    }

    static String listArtistAlbums(ListArtistAlbumsInput input) {
        Map<String, List<String>> query = page(input.market, input.limit, input.offset, 50);
        Set<String> seen = new HashSet<>();
        for (String group : input.includeGroups)
            if (!Arrays.asList("album", "single", "appears_on", "compilation").contains(group)
                    || !seen.add(group))
                throw new IllegalArgumentException("Invalid Spotify album group");
        if (!seen.isEmpty())
            query.put(
                    "include_groups",
                    Collections.singletonList(String.join(",", input.includeGroups)));
        return target("/artists/" + id(input.artistId) + "/albums", query);
    }

    static String listAlbumTracks(ListAlbumTracksInput input) {
        return target(
                "/albums/" + id(input.albumId) + "/tracks",
                page(input.market, input.limit, input.offset, 50));
    }

    static String listUserPlaylists(ListUserPlaylistsInput input) {
        return target("/me/playlists", page("", input.limit, input.offset, 50));
    }

    static String listPlaylistTracks(ListPlaylistTracksInput input) {
        return target(
                "/playlists/" + id(trim(input.playlistId)) + "/items",
                page(input.market, input.limit, input.offset, 50));
    }
}
