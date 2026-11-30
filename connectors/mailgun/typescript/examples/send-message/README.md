# Send a Mailgun message

Configure the `mailgun` connection in Dex Web and set the project environment for the Worker. From the package directory, run `npm run example:send`. Copy `examples/send-message/input.example.json`, replace the domain and addresses with a verified sending domain and a consenting recipient, then run `npm run example:send:start -- /path/to/message.json`. This submits a real email when connected to Mailgun. The Flow returns the confirmed message ID.
