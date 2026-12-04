# Dynamics 365 Sales Python connector

`Client.find_contact()` binds the `findContact` Query. `FindContactInput.email_address` selects an exact primary email; `Contact` returns `contact_id`, `full_name`, and `email_address`. The client obtains a fresh Entra client-credentials token for each attempt. Follow the [connection guide](../README.md) and run the [contact and account examples](examples/contact_lookup/README.md). The package replays the Go-recorded provider scenarios. Live Microsoft authorization has not been verified.

The package also supports listing, reading, creating, updating, and deleting accounts. Custom bindings upgrading to version 0.2.0 must supply all six operations. Applications using the built-in client receive these bindings automatically.
