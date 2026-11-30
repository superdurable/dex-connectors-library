// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import static io.superdurable.dexconnectors.spotify.SpotifyWire.require;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.*;

import java.io.IOException;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.time.DateTimeException;
import java.time.LocalDateTime;
import java.util.regex.*;

final class SpotifyReports {
    private static final JsonNodeFactory NODES = JsonNodeFactory.instance;
    private static final Pattern TIMESTAMP =
            Pattern.compile(
                    "(\\d{4}-\\d{2}-\\d{2})T(\\d{2}:\\d{2}:\\d{2})(?:[.,](\\d+))?(Z|[+-]\\d{2}:\\d{2})");

    private SpotifyReports() {}

    static ObjectNode decode(String operation, String target, byte[] body) throws IOException {
        String path = target.split("\\?", 2)[0];
        if (operation.equals("listPlaylistTracks"))
            return playlistTracks(
                    SpotifyWire.decode(body, "playlistItems", null), path.split("/")[2]);
        String resource;
        switch (operation) {
            case "getTrack":
            case "searchTracks":
            case "listAlbumTracks":
                resource = "track";
                break;
            case "getArtist":
            case "searchArtists":
                resource = "artist";
                break;
            case "getAlbum":
            case "searchAlbums":
            case "listArtistAlbums":
                resource = "album";
                break;
            case "getPlaylist":
            case "searchPlaylists":
            case "listUserPlaylists":
                resource = "playlist";
                break;
            default:
                throw new IllegalStateException("Unknown Spotify query");
        }
        if (operation.startsWith("get")) {
            JsonNode value = SpotifyWire.decode(body, resource, null);
            require(path.endsWith("/" + text(value, "id")));
            return summary(resource, value);
        }
        boolean search = operation.startsWith("search");
        JsonNode value =
                SpotifyWire.decode(body, resource + "Page", search ? resource + "s" : null);
        long limit = number(value, "limit"),
                offset = number(value, "offset"),
                total = number(value, "total");
        JsonNode rows = value.path("items");
        require(
                limit >= 1
                        && limit <= (search && !resource.equals("playlist") ? 10 : 50)
                        && offset >= 0
                        && total >= 0
                        && rows.size() <= limit);
        ObjectNode page =
                NODES.objectNode().put("limit", limit).put("offset", offset).put("total", total);
        ArrayNode values = page.putArray(resource + "s");
        for (JsonNode row : rows) values.add(summary(resource, row));
        if (offset + limit < total) page.put("nextOffset", offset + limit);
        if (operation.equals("listAlbumTracks")) page.put("albumId", path.split("/")[2]);
        return page;
    }

    private static ObjectNode summary(String resource, JsonNode value) {
        String id = SpotifyTargets.id(text(value, "id"));
        ObjectNode output =
                NODES.objectNode().put("id", id).put("name", metadata(text(value, "name"), true));
        String url = spotifyUrl(text(value.path("external_urls"), "spotify"));
        if (resource.equals("playlist")) {
            output.put("spotifyUrl", url)
                    .put("ownerUserId", metadata(text(value.path("owner"), "id"), true))
                    .put("snapshotId", metadata(text(value, "snapshot_id"), true));
            optional(output, "description", metadata(text(value, "description"), false));
            if (value.path("public").isBoolean())
                output.put("public", value.path("public").booleanValue());
            return output;
        }
        optional(output, "spotifyUrl", url);
        optional(output, "uri", uri(text(value, "uri")));
        switch (resource) {
            case "artist":
                ArrayNode genres = output.putArray("genres");
                for (JsonNode genre : value.path("genres"))
                    genres.add(metadata(genre.asText(""), true));
                break;
            case "album":
                album(value, output);
                long count = number(value, "total_tracks");
                require(count >= 0);
                output.put("totalTracks", count);
                break;
            case "track":
                long duration = number(value, "duration_ms");
                require(duration >= 0);
                output.put("durationMilliseconds", duration).set("artists", artists(value));
                if (value.path("album").isObject())
                    output.set("album", summary("album", value.get("album")));
                break;
            default:
                throw new IllegalStateException("Unknown Spotify entity");
        }
        return output;
    }

    private static ObjectNode playlistTracks(JsonNode value, String playlistId) {
        long limit = number(value, "limit"),
                offset = number(value, "offset"),
                total = number(value, "total");
        JsonNode items = value.path("items");
        require(
                items.isArray()
                        && limit >= 1
                        && limit <= 50
                        && offset >= 0
                        && total >= 0
                        && items.size() <= limit);
        ObjectNode output =
                NODES.objectNode()
                        .put("playlistId", playlistId)
                        .put("limit", limit)
                        .put("offset", offset)
                        .put("total", total);
        ArrayNode tracks = output.putArray("tracks");
        int index = 0;
        for (JsonNode item : items) {
            JsonNode track = item.path("item");
            if ("track".equals(text(track, "type")))
                tracks.add(playlistTrack(track, item, offset + index));
            index++;
        }
        output.put("skippedItems", items.size() - tracks.size());
        if (value.path("next").isTextual()) {
            require(
                    !text(value, "next").isEmpty()
                            && items.size() > 0
                            && offset <= Integer.MAX_VALUE - items.size());
            output.put("nextOffset", offset + items.size());
        }
        return output;
    }

    private static ObjectNode playlistTrack(JsonNode track, JsonNode item, long position) {
        boolean local = item.path("is_local").asBoolean() || track.path("is_local").asBoolean();
        String trackId = text(track, "id");
        if (!local || !trackId.isEmpty()) SpotifyTargets.id(trackId);
        long duration = number(track, "duration_ms"),
                disc = number(track, "disc_number"),
                index = number(track, "track_number");
        require(duration >= 0 && disc >= 0 && index >= 0 && track.path("album").isObject());
        ObjectNode output =
                attributed(track)
                        .put("position", position)
                        .put("isLocal", local)
                        .put("durationMilliseconds", duration)
                        .put("explicit", track.path("explicit").asBoolean())
                        .put("discNumber", disc)
                        .put("trackNumber", index);
        output.set("artists", artists(track));
        JsonNode sourceAlbum = track.path("album");
        ObjectNode record = attributed(sourceAlbum);
        album(sourceAlbum, record);
        optional(record, "releaseDatePrecision", text(sourceAlbum, "release_date_precision"));
        output.set("album", record);
        if (track.path("is_playable").isBoolean())
            output.put("isPlayable", track.path("is_playable").booleanValue());
        String addedBy = text(item.path("added_by"), "id");
        require(
                addedBy.getBytes(StandardCharsets.UTF_8).length <= 128
                        && !addedBy.codePoints().anyMatch(Character::isISOControl));
        optional(output, "addedByUserId", addedBy);
        optional(output, "addedAt", text(item, "added_at"));
        return output;
    }

    private static ObjectNode attributed(JsonNode value) {
        ObjectNode out = NODES.objectNode().put("name", metadata(text(value, "name"), true));
        String id = text(value, "id");
        if (!id.isEmpty()) out.put("id", SpotifyTargets.id(id));
        optional(out, "uri", uri(text(value, "uri")));
        optional(out, "spotifyUrl", spotifyUrl(text(value.path("external_urls"), "spotify")));
        return out;
    }

    private static ArrayNode artists(JsonNode value) {
        JsonNode artists = value.path("artists");
        require(artists.isArray());
        ArrayNode result = NODES.arrayNode();
        for (JsonNode artist : artists) result.add(attributed(artist));
        return result;
    }

    private static void album(JsonNode value, ObjectNode output) {
        output.set("artists", artists(value));
        String precision = text(value, "release_date_precision");
        require(
                precision.isEmpty()
                        || precision.equals("year")
                        || precision.equals("month")
                        || precision.equals("day"));
        optional(output, "releaseDate", metadata(text(value, "release_date"), false));
    }

    static String timestamp(String value) {
        Matcher parts = TIMESTAMP.matcher(value);
        require(parts.matches());
        try {
            LocalDateTime.parse(parts.group(1) + "T" + parts.group(2));
        } catch (DateTimeException invalid) {
            throw new IllegalArgumentException("Invalid Spotify timestamp");
        }
        String fraction = parts.group(3), zone = parts.group(4);
        if (fraction == null) fraction = "";
        else
            fraction =
                    fraction.substring(0, Math.min(9, fraction.length())).replaceFirst("0+$", "");
        if (!zone.equals("Z")) {
            int hours = Integer.parseInt(zone.substring(1, 3)),
                    minutes = Integer.parseInt(zone.substring(4));
            require(hours <= 24 && minutes <= 60 && hours * 60 + minutes < 24 * 60);
            int offset = hours * 60 + minutes;
            zone =
                    offset == 0
                            ? "Z"
                            : String.format(
                                    java.util.Locale.ROOT,
                                    "%s%02d:%02d",
                                    zone.substring(0, 1),
                                    offset / 60,
                                    offset % 60);
        }
        return parts.group(1)
                + "T"
                + parts.group(2)
                + (fraction.isEmpty() ? "" : "." + fraction)
                + zone;
    }

    private static String spotifyUrl(String value) {
        if (value.isEmpty()) return "";
        require(
                value.getBytes(StandardCharsets.UTF_8).length <= 2048
                        && !value.codePoints().anyMatch(Character::isISOControl));
        URI parsed = URI.create(value.replace(" ", "%20"));
        require(
                "https".equalsIgnoreCase(parsed.getScheme())
                        && "open.spotify.com".equalsIgnoreCase(parsed.getHost())
                        && parsed.getRawUserInfo() == null);
        return parsed.toASCIIString();
    }

    private static String uri(String value) {
        require(
                value.isEmpty()
                        || value.startsWith("spotify:")
                                && value.getBytes(StandardCharsets.UTF_8).length <= 2048);
        return metadata(value, false);
    }

    private static String metadata(String value, boolean required) {
        require(
                (!required || !value.isEmpty())
                        && value.getBytes(StandardCharsets.UTF_8).length <= 4096
                        && !value.codePoints().anyMatch(Character::isISOControl));
        return value;
    }

    private static String text(JsonNode value, String name) {
        return value.path(name).asText("");
    }

    private static long number(JsonNode value, String name) {
        return value.path(name).asLong(0);
    }

    private static void optional(ObjectNode object, String name, String value) {
        if (!value.isEmpty()) object.put(name, value);
    }
}
