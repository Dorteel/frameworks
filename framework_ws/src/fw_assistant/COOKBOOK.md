# fw_assistant

The `assistant` node accepts [Ask](../fw_interfaces/action/Ask.action) at `voice/ask` with skill `conversation`, a UUID hex job ID and at most 1,024 UTF-8 bytes. See the [voice guide](../../docs/VOICE.md) to enable chat.

A greeting gets a fixed answer. Explicit lookup phrases always go to the existing coordinator on `ask` with skill `lookup` and at most 256 bytes. Preserve citations and EMPTY responses. Never invent a notebook entry after a miss. Without a chat model, all other requests are also notebook searches.

With `FW_CHAT_MODEL`, other questions go to a local chat-completions server. The last four successful chat pairs are held in a deque shared by the process. Restart between users. The worker has no tools and executes no generated actions. Canceling stops the HTTP client. The separately managed model server may continue inference after disconnect. Test an unavailable server, then confirm explicit notebook requests still work.
