# WeCom connector

The Go, Python, and TypeScript connectors send messages through WeCom (WeChat Work, 企业微信), Tencent's
workplace messaging service. It offers two operations, each with its own
connection method:

| Operation | Method | Sends to |
| --- | --- | --- |
| `sendGroupRobotMessage` | `group-robot` | the one internal group chat that owns a group robot (群机器人, now called 消息推送) webhook |
| `sendApplicationMessage` | `application` | members, departments, or tags in a self-built application's (自建应用) visible range |

Personal WeChat accounts have no official API. Reaching WeChat users through
WeCom external contacts (客户联系) or WeChat Customer Service (微信客服), contacts
reads, approvals, and callback Triggers are outside this release.

```bash
go get github.com/superdurable/dex-connectors-library/connectors/tencent/wecom/go@v0.1.1
```

## Connections

A connection selects one method, so an application that uses both operations
declares two connections, such as `wecom-robot` and `wecom-app`. Each operation
selects `defect` without contacting WeCom when its connection uses the other
method.

| Setting | Default | Meaning |
| --- | --- | --- |
| `baseUrl` | `https://qyapi.weixin.qq.com` | WeCom server API origin; override only for a test server or an approved proxy |
| `timeout` | `10s` | bound on one WeCom HTTP request |
| `maxResponseBytes` | `262144` | bound on one WeCom JSON response |

### Group robot

In the WeCom app, open an internal group chat, then chat settings > 消息推送
(Message Push, formerly 群机器人) > 添加 (Add). Copy only the value after `key=`
in the webhook address `https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=...`
into the secret `webhook_key` credential. Anyone holding the key can post to
the group; remove the robot and add a new one to revoke it. WeCom accepts at
most 20 robot messages per minute
([group robot guide](https://developer.work.weixin.qq.com/document/path/91770)).

### Self-built application

In the [admin console](https://work.weixin.qq.com/wework_admin/frame#apps),
open 应用管理 (App Management) > 自建 (Self-built) and create or select an
application. Set its 可见范围 (Visible Range) to every recipient. Store:

- `corp_id`: 我的企业 (My Company) > 企业信息 (Company Info) > 企业ID;
- `agent_id`: the application's AgentId, a positive decimal integer;
- `corp_secret`: the application's Secret > 查看 (View), delivered to an
  administrator's WeCom app. It is a secret credential.

WeCom can accept a self-built application's calls only from the trusted IP
addresses under 开发者接口 (Developer API) > 企业可信IP (Trusted Company IP).
Add the public egress IP of every Dex Worker. If the console asks for a 可信域名
(trusted domain) or a 接收消息 (Receive Messages) server URL first, configure
one of them. Calls from other IPs fail with errcode 60020, which the connector
reports as `providerRejected`.

## Operations

### `sendGroupRobotMessage`

Posts one `text` (at most 2048 UTF-8 bytes, optional `mentionedUserIds` and
`mentionedMobileNumbers`, where `@all` mentions everyone) or `markdown` (at
most 4096 UTF-8 bytes) message. The result records the message type and
content size, never the content.

WeCom robot posts accept no idempotency key, return no message ID, and cannot be
read back. The operation therefore uses sync Execute durability and the
`singledispatch` fence, which counts possible posts across attempts. It is a
`limited` Mutation: an unknown outcome posts again while possible posts stay
below the operation's `maxSends` (default 3), so the group may show a
duplicate, and selects `uncertain` at the cap. After errcode 0 the fence saves
an acceptance marker, so a later attempt of the same Step selects `sent`
without posting again. Set the Step's `MaxSends` to 1 to forbid every
automatic repost.

| Outcome | Selected when |
| --- | --- |
| `sent` | errcode 0, or a later attempt after errcode 0 was checkpointed |
| Retry | errcode -1 (system busy), 45009 (frequency limit, retried after one minute), or 45033 (concurrency limit); HTTP 429 or 503; a DNS, dial, or proxy CONNECT failure of net/http's own Transport before a connection was made; temporarily unavailable credentials, such as an unreachable credential broker; or an unreadable checkpoint |
| Retry and post again below the cap | HTTP 5xx other than 503, 408, 409, or any 4xx other than 400, 401, 403, 404, 411, 413, 414, 415, and 422; one of those refusal statuses whose body is interrupted, oversized, or reports errcode 0; a malformed or oversized 2xx response; any other transport failure, including any transport failure of a custom `WithHTTPClient` RoundTripper; or a lost Worker |
| `providerRejected` | on a first post, any other errcode, such as 93000 (invalid webhook or robot removed), 93004 (robot disabled), or 45002 (content too large), or HTTP 400, 401, 403, 404, 411, 413, 414, 415, or 422 with a readable body |
| `uncertain` | an unknown outcome at the send cap; a 2xx whose body breaks mid-read, because WeCom answered and the post may exist; or a refusal, a connection that is not `group-robot`, missing or reauthorization-required credentials, or a malformed `webhook_key` after an earlier possible post |
| `defect` | invalid input, a connection that is not `group-robot`, missing or reauthorization-required credentials, or a malformed `webhook_key` before any possible post; nothing was posted |

Wire `uncertain` only when the application can ask a person to check the
group chat; unwired, it fails the Flow so the outcome stays visible.

### `sendApplicationMessage`

Sends one `text` or `markdown` message of at most 2048 UTF-8 bytes to
`toAllMembers`, or to at most 1000 `toUserIds`, 100 `toDepartmentIds`, and 100
`toTagIds`. `isConfidential` makes a text message unforwardable and
watermarked. The result holds WeCom's `messageId` (msgid) and the
`invalidUserIds`, `invalidDepartmentIds`, `invalidTagIds`, and
`unlicensedUserIds` that WeCom skipped; WeCom still delivers to the remaining
recipients.

Every request sets `enable_duplicate_check` to 1 and `duplicate_check_interval`
to 14400 seconds, the documented four-hour maximum
([message/send](https://developer.work.weixin.qq.com/document/path/90236)).
Each attempt sends byte-identical JSON, so WeCom should suppress the repeat of
an accepted message. How WeCom answers a suppressed repeat is unconfirmed, so
the operation does not rely on it alone: like `sendGroupRobotMessage`, it uses
sync Execute durability and the `singledispatch` fence and is a `limited`
Mutation. An unknown outcome sends again only while possible sends stay below
the operation's `maxSends` (default 3) and selects `uncertain` at the cap; set
the Step's `MaxSends` to 1 to forbid every automatic resend. After errcode 0
the fence saves the msgid, so a later attempt of the same Step selects `sent`
without sending again; that result carries the msgid but empty
skipped-recipient lists, which were not saved. Two consequences of the
duplicate check follow:

- WeCom also suppresses an identical message (same recipients, type, and
  content) that another Flow sends within four hours. Include a distinguishing
  detail, such as an incident ID or time, when repeated identical
  notifications must all arrive.
- The default one-hour Execute retry window stays inside the four-hour
  interval. Under an `ExecuteRetry` override that runs longer, a retry that
  starts 3 hours 50 minutes or more after the Step's first attempt
  (`DuplicateCheckResendCutoff`, measured from Dex's `FirstAttemptAt`) selects
  `uncertain` instead of sending, because WeCom would no longer suppress a
  repeat. The ten-minute margin covers request time and clock skew.

| Outcome | Selected when |
| --- | --- |
| `sent` | errcode 0, including partial delivery, or a later attempt after errcode 0 was checkpointed |
| Retry | errcode -1, 45009, or 45033; errcode 40014, 41001, or 42001 after discarding the cached token; HTTP 429 or 503; a failed or retryable token request; a DNS, dial, or proxy CONNECT failure of net/http's own Transport before a connection was made; temporarily unavailable credentials, such as an unreachable credential broker; or an unreadable checkpoint |
| Retry and send again below the cap | HTTP 408, 409, 5xx other than 503, or any status other than 2xx and 400, 401, 403, 404, 411, 413, 414, 415, and 422; one of those refusal statuses whose body is interrupted, oversized, or reports errcode 0 or a msgid; a malformed or oversized 2xx response; any other transport failure; or a lost Worker; each only before `DuplicateCheckResendCutoff` |
| `providerRejected` | on a first send, a refused token request, such as 40001 (invalid secret), 40013 (invalid corp ID), or 60020 (untrusted IP), or a refused send, such as 81013 (no valid recipient), 40056 (invalid AgentId), or 301002 (token for another application), or HTTP 400, 401, 403, 404, 411, 413, 414, 415, or 422 with a readable body |
| `uncertain` | an unknown outcome at the send cap; a 2xx whose body breaks mid-read, or errcode 0 with malformed fields, because WeCom answered and the message may be delivered; a retry at or after `DuplicateCheckResendCutoff` after a possible send; or, after a possible send, a refused token request, a refused send, missing or reauthorization-required credentials, or malformed application credentials |
| `defect` | invalid input, a connection that is not `application`, missing or reauthorization-required credentials, or malformed application credentials before any possible send; nothing was sent |

The operation never retries 40001 or 40013, because WeCom can block an IP that
repeats a wrong secret.

### Access tokens

`gettoken` exchanges the corp ID and secret for an access token valid for 7200
seconds, and WeCom rate-limits callers that do not cache it
([gettoken](https://developer.work.weixin.qq.com/document/path/91039)). The
`Client` keeps one token per corp ID and SHA-256 fingerprint of the secret in
memory, so connections that share a `Client` never evict each other's token,
and renews each five minutes before expiry. Concurrent Steps share one exchange
per key. A rotated secret never reuses the previous token, and a token that
WeCom revokes early is discarded before the retry. Cache entries are never
removed, so their number is bounded by the distinct credentials one `Client`
serves during its lifetime.

The token is not a stored credential. `gettoken` is a query-string GET, not an
OAuth 2.0 client-credentials grant, so the manifest declares no token grant and
a host cannot mint the token for a shared connection. Each Worker process
exchanges its own token, once per two hours per application.

## Security

Webhook keys, application secrets, and access tokens travel in WeCom query
strings. The connector never copies a request URL, transport error, or WeCom
`errmsg` into a failure, result, receipt, or log; failures name only the
errcode. Message content stays in Flow input and is not repeated in results.

## Runnable examples

- [Group robot message](go/examples/group-robot-message/README.md) posts one
  message through the `wecom-robot` connection.
- [Application message](go/examples/application-message/README.md) sends one
  message through the `wecom-app` connection.

## Verification

From `connectors/tencent/wecom/go`:

```bash
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
GOWORK=off go test -p 1 -tags=integration ./... -count=1
```

The integration tests need a running `dexcli dev -durability
process-crash-safe` and use `DEX_FLOW_SERVICE_ADDRESS` when it is not
`127.0.0.1:8801`. They run both examples on real Dex against the generated
`wecommock` connection and against local fake WeCom servers, including a robot
post retried after errcode -1, a robot post that is reposted only up to the
send cap after dropped connections, and an application send retried with
identical bytes and a cached token, plus a robot post received by WeCom while
its Worker is force-stopped: the attempt on the replacement Worker reads the
claim checkpoint, counts that post, and reposts once below the cap. With the release artifact loaded through `dexcli dev
--connector-release-override`, Dex Web Connectors rendered both senders as
**Local override**, with their guides, every field, and the displayed defaults;
no credential was saved.

Not verified against WeCom itself: no live robot post or application send has
run, and these provider behaviors remain unconfirmed:

- the response WeCom returns when duplicate checking suppresses a repeat; the
  connector expects errcode 0, and any other errcode on a resend selects
  `uncertain`, because the first send may have been delivered;
- the HTTP status and body of errcodes -1, 45009, and 45033 on the robot
  webhook, assumed to be HTTP 200 like other WeCom errors;
- which applications require trusted IPs, whether 可信域名 must come first, and
  the console paths named above, including 消息推送 in current WeCom clients;
- whether a new `gettoken` call invalidates the previous token;
- whether WeCom measures `duplicate_check_interval` from the first accepted
  send; the cutoff assumes it does and that the Worker clock is within ten
  minutes of Dex's `FirstAttemptAt`.

## Python

The [Python package](python/) implements both group robot and self-built application message Mutations. Its runnable examples exercise both paths through a Dex Worker and Client with synthetic provider responses. WeCom live authorization and delivery are not yet verified.

## TypeScript

Install `@superdurable/connector-wecom@0.1.0`. Both Mutation operations are available through the generated TypeScript Steps. See [the TypeScript README](typescript/README.md) and [runnable examples](typescript/examples/basic/README.md). The TypeScript package replays all 22 Go conformance scenarios; live WeCom authorization remains unverified.

## Java

The [Java Worker examples](java/README.md) implement `sendGroupRobotMessage` on `wecom-robot` and `sendApplicationMessage` on `wecom-app`. The application Worker caches access tokens and uses WeCom duplicate checking with a bounded resend window.

## Rust

The [Rust Workers](rust/README.md) implement `sendGroupRobotMessage` on `wecom-robot` and `sendApplicationMessage` on `wecom-app`. The application Worker refreshes rejected tokens and bounds resends by the WeCom duplicate-check window.
