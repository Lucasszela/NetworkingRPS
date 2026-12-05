# MESSAGE FRONTERS MEANING
#   % - sending a repeat variable packet
#   $ - sending a choice variable packet
#   # - server message: opponent left the game

import socket
import time
import random
import os
def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

choice = ""
choices = ["rock", "paper", "scissors"]
repeat = True

def choose():
    choiceInt = str(input("Please choose the number of the option you want to select:\n\n(1) Rock\n(2) Paper\n(3) Scissors\n\n"))
    if choiceInt == "1":
        return "$rock"
    elif choiceInt == "2":
        return "$paper"
    elif choiceInt == "3":
        return "$scissors"
    else:
        return "$" + random.choice(choices)

def main():
    global repeat
    serverAddress = "10.220.41.13"
    # "10.220.41.13" #lucas laptop
    serverPort = 5000

    clientSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        clientSocket.connect((serverAddress, serverPort))
    except ConnectionRefusedError:
        print("Could not connect to the server.")
        return
    print(f"Connected to {serverAddress}:{serverPort}\n")

    while repeat == True:
        choice = choose()

        try:
            clientSocket.sendall(choice.encode("utf-8"))
            response = clientSocket.recv(1024)
            message = response.decode('utf-8')

            if message == "":
                print("Lost connection to the server.")
                break
            if message[:1] == "#":
                print(message[1:])
                break

            print(f"SERVER: {message}")
            repeatPrompt = str(input(""))
            if repeatPrompt.upper() == "Y":
                pass
            else:
                clientSocket.sendall("%N".encode("utf-8"))
                repeat = False

        except socket.timeout:
            print("Request timed out.\n")

    clientSocket.close()


if __name__ == "__main__":
    main()