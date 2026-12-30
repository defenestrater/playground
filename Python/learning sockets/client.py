#! /usr/bin/env python3

#this will be a client, it will ask the server for data, then receve it once sent
#

import socket
import tqdm
import os
import hashlib


#ip/port to send to
HOST = "127.0.0.1"
PORT = 5001
#the size we are receiving
SIZE = 4096
SEPARATOR = "<SEPARATOR>" #used to sepporate data
KEY = "The Key" #hopfully move this to an env later

#functions
def receveFile(outname):
    progress = tqdm.tqdm(range(int(fsize)), f"Receiveing {outname}", unit="B",unit_scale=True, unit_divisor=1024)
    with open(outname, "wb") as f:
        while True:
            #read 1024 bytes from the socket (recive)
            bytes_read = s.recv(SIZE)
            if not bytes_read:
                #nothing is recv end receveing
                break
            f.write(bytes_read)
            progress.update(len(bytes_read))

def hashfile(file, checksum):
    with open(file, "r") as f:
        readfile = f.read()
    hash = hashlib.sha256(readfile.encode())
    hash = hash.hexdigest()
    print(f"hash of receved file: {hash}")
    print(f"checksum hash {checksum}")
    if hash == checksum:
        print("The hashes match, the file is good")
    else:
        print("the hashes do not match, an error has occored.")


fname = "data.txt"
#make the scocket to send data over
s = socket.socket()
#connect to the host
print(f"[+] Connecting to {HOST}:{PORT}")
s.connect((HOST,PORT))
print("[+] Connected.")

#this line sends the name of the file and the key
s.send(f"{fname}{SEPARATOR}{KEY}".encode()) #send encoded data

#need to RX the message containg the confermation and the filesize
receved = s.recv(SIZE).decode()
#print(receved)
if SEPARATOR in receved:
    msg, fsize, sha256 = receved.split(SEPARATOR)
    print(f"receved msg: {msg}")
    print(f"filesize is {fsize} bytes")
    receveFile("output.txt")
    hashfile("output.txt", sha256)
elif receved == "error 800":
    print("The server returned error 800 (bad packet)")
elif receved == "error 810":
    print("the server returned error 810 (bad auth)")




s.close()
