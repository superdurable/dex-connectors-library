# Miro TypeScript connector

This package implements all five read operations for Dex TypeScript Flows. Read a board by ID, page through accessible boards and board members by offset, page through items by cursor, or read one item. The results expose board IDs and names, item IDs, types and available text, and member IDs and roles. Go-recorded conformance scenarios verify requests, branches, retries, and outputs. [Runnable Flows](examples/board-inspection/README.md)

Create a Developer team app in [Miro Your apps](https://miro.com/app/settings/user-profile/apps), grant `boards:read`, install and authorize the app, and enter its opaque token in Dex Web secret `access_token`. Leave `baseUrl` blank for the public API endpoint. See the [connector README](../README.md) and [runnable example](examples/board-inspection/README.md). Real Miro authorization remains unverified.
