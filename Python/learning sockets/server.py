#! /usr/bin/env python3

#Server that sends a file, hash, and key on request from the client
# loosly based on this artical https://www.geeksforgeeks.org/python/file-transfer-using-tcp-socket-in-python/
# and this one https://thepythoncode.com/article/send-receive-files-using-sockets-python
# things i want to add further down the line:
#
# -Encryption in transet
# -a .env or simmaler that will store encryption keys and the names/location of files to server
# -figure out how to send whole file structres
# -A hash to check file integrety (done)
# -a password or key needed to send data, drops other requests. (done)


import socket
import tqdm
import os
import hashlib

#ip/port to listen on, bind to 0.0.0.0 to listen outside of localhost
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 5001
#the size we are receiving
BUFFER_SIZE = 4096
SEPARATOR = "<SEPARATOR>" #used to sepporate data
KEY = "The Key"
ERROR_BAD_AUTH = "error 810"
ERROR_BAD_PACKET = "error 800"
#the socket
s = socket.socket()
#bind the socket to the local address
s.bind((SERVER_HOST, SERVER_PORT))


#functins
def hashmaker(file):
    with open(file, "r") as f:
        readfile = f.read()
    hashedfile = hashlib.sha256(readfile.encode())
    return hashedfile.hexdigest()

def sendfile(name, size):
    progress = tqdm.tqdm(range(size), f"Sending {name}", unit="B", unit_scale=True, unit_divisor=1024)
    client_socket.send(f"sending file{SEPARATOR}{size}{SEPARATOR}{hashmaker(name)}".encode())
    with open(name, "rb") as f:
        while True:
            #read bytes from the file
            bytes_read = f.read(BUFFER_SIZE)
            if not bytes_read:
                #transmission is done
                break
            #use sendall to assure transimission in
            # busy networks
            client_socket.sendall(bytes_read)
            #update the progress bar
            progress.update(len(bytes_read))

    #close the client socket
    client_socket.close()

s.listen(5)
print(f"[*] Listening as {SERVER_HOST}:{SERVER_PORT}")

#accept connections if their are any

while True:
    client_socket, address = s.accept()

    #print if connection is made
    print(f"[+] {address} is connected.")


    try:
        #recive file info
        #receive using the client socket, not the server one.
        recived = client_socket.recv(BUFFER_SIZE).decode() #decode is needed as the client sent it in utf8 (what happens if the packet is not encoded?)
        if SEPARATOR not in recived:
            print(f"unable to parese receved packet, it does not contain {SEPARATOR}")
            print(f"printing incomeing packet: {recived}")
            print("Ending bad connection")
            client_socket.send(f"{ERROR_BAD_PACKET}".encode())
            client_socket.close()

        filename, key = recived.split(SEPARATOR)

        if key != KEY:
            print("Key mismatch, rejecting unathorized packet")
            print(f"key was {key}, expected {KEY}")
            client_socket.send(f"{ERROR_BAD_AUTH}".encode())
            print("Ending bad connection")
            client_socket.close()
        else:
            #remove absolute path if it is their
            filename = os.path.basename(filename)
            #get the size of the file
            filesize = os.path.getsize(filename)
            #print(f"this is the filesize {filesize}")
            #this code will send the file with filename and filesize
            # it needs to be changed to get the filesize from the file insted of the client
            # it should send back a hash and the filesize to the client
            sendfile(filename,filesize)


    except:
        print("an error ocered, closeing socket. ")
        client_socket.close()
