import socket
import threading

#addr= ipconfig.gethostbyname()
nickname = input('choose a nickname:  ')
format = 'uf-8'
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect('127.0.0.1', 5050)


def recieve():
    while True:
        try:
            message = client.recv(1024).decode(format)
            if message == 'nick':
                client.send(nickname.encode(format))
            else:
                print(message)
        except:
            print('error')
            client.close()
            break
        
def write():
    while True:
        message = f"{nickname}: {input("")}"
        client.send(message.encode(format))
recieve_thread = threading.thread(target=recieve)
recieve_thread.start()

write_thread = threading.Thread(target=write)
write_thread.start()