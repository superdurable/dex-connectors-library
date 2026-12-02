# ElevenLabs connector for Python

Install with `pip install dex-connector-elevenlabs==0.2.0`. The package requires
`dex-connectors-sdk==0.14.0` and `dex-python-sdk>=1.28.0`, and implements all ten manifest operations.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `listVoices` | `new_list_voices_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `createSpeech` | `new_create_speech_step` | `created` | `providerRejected`, `invalidResponse`, `defect` |
| `listModels` | `new_list_models_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `listHistoryItems` | `new_list_history_items_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getHistoryItem` | `new_get_history_item_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `deleteHistoryItem` | `new_delete_history_item_step` | `deleted` | `providerRejected`, `invalidResponse`, `defect` |
| `getVoice` | `new_get_voice_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `editVoiceMetadata` | `new_edit_voice_metadata_step` | `edited` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `deleteVoice` | `new_delete_voice_step` | `deleted` | `providerRejected`, `invalidResponse`, `defect` |
| `updateVoiceSettings` | `new_update_voice_settings_step` | `updated` | `notFound`, `providerRejected`, `defect` |

`listVoices` reads one page of `/v2/voices` with an optional page size from 1
through 100 and the preceding page's token. `createSpeech` posts text to
`/v1/text-to-speech/<voiceId>` with `output_format=mp3_44100_128`, defaults the
model to `eleven_multilingual_v2`, and returns the bounded MP3 as base64.

Generation is billed, so `createSpeech` uses sync durability, a 150-second
Execute timeout, and at most three attempts within five minutes. Both
operations retry on 408, 429, 5xx, and transport failures; any other non-200
status selects `providerRejected`.

## Authorization

Create a Dex Web connection named `elevenlabs` as described in the
[connector README](../README.md#authorization-and-configuration). The API key
travels only in the `xi-api-key` header and is resolved for every attempt.

## Example

[`examples/demo`](examples/demo/flow.py) lists one page of voices. Run the
Worker with `uv run python -m examples.demo.worker` after `dexcli dev` has
loaded a project containing the `elevenlabs` connection.

## Tests

`elevenlabsmock.Mock` scripts all ten operations and defaults to the manifest
answers. Run `uv run pytest tests` for provider parity and manifest contract
checks.

The [operation Flows](examples/demo/operations.py) exercise model discovery, history metadata and deletion, and voice reads, edits, settings, and deletion. History results contain operational metadata. Voice metadata edits send multipart fields, and updating settings replaces the five supplied values.

Custom connections passed to `new_connection_with_operations` must provide all ten operations. Live ElevenLabs authorization and provider behavior remain unverified.
