"""Isolated, cancellable client for a trusted local chat-completions server."""

import http.client
import json
import sys


def main():
    request = {"model": sys.argv[2], "messages": json.load(sys.stdin), "max_tokens": 128,
               "stream": False}
    client = http.client.HTTPConnection("127.0.0.1", int(sys.argv[1]), timeout=25)
    try:
        client.request("POST", "/v1/chat/completions", json.dumps(request),
                       {"Content-Type": "application/json"})
        response = client.getresponse()
        if response.status != 200:
            raise RuntimeError("Chat failed")
        body = response.read(65537)
        if len(body) > 65536:
            raise ValueError("Oversized response")
        reply = json.loads(body)["choices"][0]["message"]["content"]
        if not isinstance(reply, str):
            raise ValueError("Missing answer")
        print(reply)
    finally:
        client.close()


if __name__ == "__main__":
    main()
