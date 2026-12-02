#!/usr/bin/env python3
"""Minimal JSON-lines client for Facet 97."""

import argparse
import json
import socket


def receive(stream):
    line = stream.readline()
    if not line:
        raise ConnectionError("service closed the connection")
    return json.loads(line)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("host")
    parser.add_argument("port", type=int)
    args = parser.parse_args()

    with socket.create_connection((args.host, args.port)) as connection:
        connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        stream = connection.makefile("rwb")
        print(json.dumps(receive(stream), indent=2))
        print("Enter one JSON request per line. Press Ctrl-D to exit.")
        try:
            while True:
                request = input("> ")
                stream.write(request.encode() + b"\n")
                stream.flush()
                print(json.dumps(receive(stream), indent=2))
        except EOFError:
            pass


if __name__ == "__main__":
    main()

