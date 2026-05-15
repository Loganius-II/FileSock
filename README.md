# FileSock
File sock uses python to make a TCP socket server that listens for incoming connections. When a client connects, they can send a file to the server, which will save it to a specified directory.

## Basic Usage
1. Clone the repository:
   ```
   git clone https://github.com/loganius-ii/FileSock.git
    ```

2. Open a terminal and navigate to the project directory and run the server:
   ```
   python filesock.py server --host 192.168.1.45
   ```
3. In another terminal, navigate to the project directory and run the client to connect and send a file:
   ```
   python filesock.py client -f './banana.png'
   ```

## Add to path
```
setx /M PATH "%PATH% C:\Users\username\\FileSock\filesock.exe"
```

```
filesock -h
```

### For more options, run:
```
python filesock.py --help
python filesock.py server --help
python filesock.py client --help
```