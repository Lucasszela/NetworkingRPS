# MESSAGE FRONTERS MEANING
#   % - sending a repeat variable packet
#   $ - sending a choice variable packet
#   # - server message: opponent left the game

import socket
import threading
import queue
import customtkinter as ctk

serverAddress = "10.220.41.13"
# "10.220.41.13" #lucas laptop
serverPort = 5000

clientSocket = None
messages = queue.Queue()
buttons = []


# Networking
def connect():
    global clientSocket
    clientSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    clientSocket.settimeout(5)
    try:
        clientSocket.connect((serverAddress, serverPort))
    except OSError:
        label.configure(text="Could not connect to the server.")
        return
    clientSocket.settimeout(None)
    label.configure(text=f"Connected to {serverAddress}:{serverPort}\nChoose an option")
    set_buttons("normal")
    threading.Thread(target=listen, daemon=True).start()

def listen():
    while True:
        try:
            data = clientSocket.recv(1024)
        except OSError:
            data = b""
        message = data.decode("utf-8")
        messages.put(message)
        if message == "" or message [:1] == "#":
            break

def check_messages():
    while not messages.empty():
        message = messages.get()
        if message == "":
            game_over("Lost connection to the server.")
            return
        if message[:1] == "#":
            game_over(message[1:])
            return
        result = message.split("\n\nWould you like")[0]
        label.configure(text=result)
        again_frame.pack(pady=15)
    root.after(100, check_messages)

# button actions
def set_buttons(state):
    for button in buttons:
        button.configure(state=state)

def button_clicked(value):
    label.configure(text=f"You chose: {value}, waiting for opponent...")
    set_buttons("disabled")
    try:
        clientSocket.sendall(("$" + value.lower()).encode("utf-8"))
    except OSError:
        game_over("Lost connection to the server.")

def play_again():
    again_frame.pack_forget()
    label.configure(text="Choose an option")
    set_buttons("normal")

def quit_game():
    try:
        clientSocket.sendall("%N".encode("utf-8"))
        clientSocket.close()
    except (OSError, AttributeError):
        pass
    root.destroy()

def game_over(text):
    label.configure(text=text)
    set_buttons("disabled")
    again_frame.pack_forget()

# game window

def build_gui():
    global root, label, again_frame
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()  # create the main window
    root.title("Rock Paper Scissors")
    root.geometry("450x300")


    label = ctk.CTkLabel(root, text="Connecting...", font=("Arial", 16), wraplength=400)
    label.pack(pady=20)

    for choice in ["Rock", "Paper", "Scissors"]:
        button = ctk.CTkButton(root, text=choice, state="disabled", command=lambda c=choice: button_clicked(c))
        button.pack(pady=5)
        buttons.append(button)

    again_frame = ctk.CTkFrame(root, fg_color="transparent")
    ctk.CTkButton(again_frame, text="Play Again", command=play_again).pack(side="left", padx=5)
    ctk.CTkButton(again_frame, text="Quit", command=quit_game).pack(side="left", padx=5)


    root.protocol("WM_DELETE_WINDOW", quit_game)

def main():
    build_gui()
    root.after(100, connect)
    root.after(100, check_messages)
    root.mainloop()

if __name__ == "__main__":
    main()

