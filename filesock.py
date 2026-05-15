# Server that listens for connections for the reverse proxy
import socket
import math
from time import sleep
import sys
import argparse
import os

##### HELP DOCS ######
'''
usage: filesock.py server [-h] [-P PATH] [-N NAME] [--host HOST] [--port PORT] [--packet-size SIZE]

Start file receiving server.

options:
  -h, --help            show this help message and exit
  -P PATH, --path PATH  Folder to save received files (default: current directory)
  -N NAME, --name NAME  Override filename (default: original name from sender)
  --host HOST           Host to bind (default: localhost)
  --port PORT           Port to listen on (default: 9999)
  --packet-size SIZE    Packet size in bytes (default: 1024)
'''

'''
usage: filesock.py client [-h] -f FILE [--host HOST] [--port PORT] [--packet-size SIZE]

Send a file to a server.

options:
  -h, --help            show this help message and exit
  -f FILE, --file FILE  Path to file to send (required)
  --host HOST           Server IP/host (default: localhost)
  --port PORT           Server port (default: 9999)
  --packet-size SIZE    Packet size in bytes (default: 1024)
'''
#################

def build_parser():
    parser = argparse.ArgumentParser(
        prog="filesock.py",
        description="File socket tool for sending and receiving files over TCP."
    )

    subparsers = parser.add_subparsers(dest="mode", required=True)

    # ================= SERVER =================
    server = subparsers.add_parser(
        "server",
        help="Start file receiving server",
        description="Start file receiving server."
    )

    server.add_argument(
        "-P", "--path",
        default="./",
        help="Folder to save received files (default: current directory)"
    )

    server.add_argument(
        "-N", "--name",
        default='file',
        help="Override filename (default: 'file')"
    )

    server.add_argument(
        "--host",
        default="localhost",
        help="Host to bind (default: localhost)"
    )

    server.add_argument(
        "--port",
        type=int,
        default=9999,
        help="Port to listen on (default: 9999)"
    )

    server.add_argument(
        "--packet-size",
        type=int,
        default=1024,
        help="Packet size in bytes (default: 1024)"
    )

    # ================= CLIENT =================
    client = subparsers.add_parser(
        "client",
        help="Send a file to a server",
        description="Send a file to a server."
    )

    client.add_argument(
        "-f", "--file",
        required=True,
        help="Path to file to send"
    )

    client.add_argument(
        "--host",
        default="localhost",
        help="Server IP/host (default: localhost)"
    )

    client.add_argument(
        "--port",
        type=int,
        default=9999,
        help="Server port (default: 9999)"
    )

    client.add_argument(
        "--packet-size",
        type=int,
        default=1024,
        help="Packet size in bytes (default: 1024)"
    )

    return parser

def run_server(args):
    PATH, NAME, HOSTING_ADDR, PORT, PACKET_SIZE = args.path, args.name, args.host, args.port, args.packet_size

    # create the server
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOSTING_ADDR, PORT))

    # listen for a connection
    server.listen(1)

    print('server listening for connection...')
    client, _ = server.accept()
    print('connected!')

    def progress_bar(progress:int):
        #progress is out of 20
        if progress > 20:
            return
        print(
            '\r['+'#'*progress+'-'*(20-progress)+']', end='', flush=True
        )

    # track whether or not an image is currently being sent
    recv_image = False

    image_bytes = b''

    file_size = None

    total_bytes_recv = 0

    while True:

        recv_bytes = client.recv(PACKET_SIZE)

        if recv_bytes.decode(errors='replace').startswith('<IMAGE START>'):
            recv_image = True
            file_size = int(client.recv(PACKET_SIZE).decode())
            FILE_EXT = client.recv(PACKET_SIZE).decode()
            print(f'Beginning {file_size} byte image download...')

            progress_bar(0)

        elif total_bytes_recv >= file_size:
            recv_image = False
            print('\nDownload Complete!')
            # write to file
            with open(f'{PATH}{NAME}{FILE_EXT}', 'wb') as f:
                f.write(image_bytes)

            break

        elif not recv_bytes:
            continue

        elif recv_image:
            # recieve bytes
            image_bytes += recv_bytes

            # update progress
            total_bytes_recv = len(image_bytes)

            # calculate percent progress
            pct_progress = (total_bytes_recv / file_size) * 100

            # calculate bars of progress to show
            # since its 20 total bars, one bar is 5%
            bars = math.floor(pct_progress / 5)

            part = total_bytes_recv
            whole = file_size
            progress_bar(bars)

    # close connection
    server.close()

def run_client(args):
    IMAGE_PATH, SERVER_ADDR, PORT, PACKET_SIZE = args.file, args.host, args.port, args.packet_size

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.connect((SERVER_ADDR, PORT))

    with open(IMAGE_PATH, 'rb') as f:
        file_bytes = f.read()

    def send_image(file_bytes):
        server.send('<IMAGE START>'.encode())
        # send file size
        file_size = str(os.path.getsize(IMAGE_PATH))
        server.send(file_size.encode())
        # send file extension
        file_ext = os.path.splitext(IMAGE_PATH)[1]
        server.send(file_ext.encode())

        # begin sending part of the file in packets

        num_of_packets =  math.ceil(int(file_size) / PACKET_SIZE)

        for i in range(num_of_packets):
            cursor_start = i * PACKET_SIZE
            current_bytes = file_bytes[cursor_start: cursor_start + PACKET_SIZE]

            if not current_bytes:
                break  # safety stop if we somehow go past EOF

            server.send(current_bytes)




    send_image(file_bytes)
    server.close()

def main():
    args = build_parser().parse_args()

    if args.mode == "server":
        run_server(args)
    elif args.mode == "client":
        run_client(args)

if __name__ == '__main__':
    main()