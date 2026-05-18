"""import threading
import socket

host = '127.0.0.1'
port = 5050
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((host , port))
server.listen()
format = 'utf-8'

clients = []
nicknames = []

def broadcast(message):
    for client in clients:
        client.send(message)
        #this is how you broadcast messages
        

def handle(client):
    while True:
        try:
            message = client.recv(1024)
            broadcast(message)
        except:
            index = clients.index(client)
            clients.remove(client)
            client.close()
            nickname = nicknames[index]
            nicknames.remove(nickname)
            broadcast(f"{nickname} left the chat").encode(format)
            break

def recieve():
    while True:
        client, address = server.accept()
        print(f'connected with {str(address)}')
        
        client.send('nick'.encode(format))
        nickname = client.recv(1024).decode(format)
        nicknames.append(nickname)
        clients.append(client)
        print(f"{nickname}created")
        broadcast(f'{nickname} joined the chat'.encode(format))
        client.send('connectec to the server '.encode(format))
        
        thread = threading.thread(target=handle, args=(client))
        thread.start()



recieve()"""
"""🎯 Goals for the rewrite

We will:

✅ Use constants in ALL_CAPS

✅ Use a length-prefixed protocol (real TCP hygiene)

✅ Separate configuration, networking, and application logic

✅ Handle errors explicitly (no bare except)

✅ Clean up threading

✅ Make disconnects graceful

✅ Avoid obvious race-condition footguns"""


import socket
import threading
#=========
#configuration
#=========
HEADER = 64
PORT = 5050
HOST = "127.0.0.1"
ADDR = (HOST, PORT)

FORMAT= "utf-8"
DISCONNECT_MESSAGE = "!DISCONNECT"
#=======
#SERVER SETUP
#=======
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(ADDR)#why do we bind?

#shares state (protected by a lock()
clients = {}
clients_lock = threading.Lock()

#=========
# message helpers
# ========

def send_message(conn, msg):
    message = msg.encode(FORMAT)
    msg_length= str(len(message)).encode(FORMAT)
    msg_length += b' '*(HEADER-len(msg_length))#idon't undrestand this part, why do we have to do that?
    #Why do we pad the header? TCP is a stream not a message
    #without this You don’t know where one message ends and the next starts.|So we do this:Always send exactly 64 bytes of header,Header = message length as text,Pad the rest with spacesThis is industry-standard TCP framing.
    conn.sendall(msg_length)
    conn.sendall(message)
    
def recieve_message (conn):#what is this conn, why here we have one input but in def send_message we had two inputs?
    #conn = the TCP connection to ONE client | conn → one phone call inside the building
    #addr = the client’s IP + port
    msg_length = conn.recv(HEADER).decode(FORMAT).strip()#here in this decode encode, we can use stronger encryption protocols like aes ans so on two.. to achieve most secure chat
    if not msg_length:
        return None #why what is if not message length? it means if we dont recive anything?
    msg_length = int(msg_length)#why did we have to int it?
    return conn.recv(msg_length).decode(FORMAT)

def broadcast(message, exclude_conn=None):#what is this exclude_conn and what it dose?/also in iot there are some devices that broadcast to any device in the near 10 meter zone, is that written like this too?
    with clients_lock:
        for conn in clients:
            if conn != exclude_conn:
                try:
                    send_message(conn, message)
                except OSError:
                    pass #client likely disconnected

def handle_client(conn, addr):
    print(f"[new connection]{addr} connected.")
    
    try:
        send_message(conn, "NICK")#this server only handles a hardcoded client nicknamed nick? i want to make it dynamic and clients choose their own stuff
        nickname = recieve_message(conn)#or here this function asks for the client's nickname at connected?
        
        if not nickname:
            conn.close()
            return 
        
        with clients_lock:#what is clients_lock, what it doese? is it some sort of password requirement?
            clients[conn] = nickname#why inside this list[]we have an input called conn, and what happens when we equal it to the nickname, will it become clients[nickname]? then why not just put it like : clients[]=nickname from the start? do we not save these nicknames in some sort of dictionary or list?
            
        broadcast(f"{nickname}joined the chat.")
        send_message(conn, "connected to the server.")
        
        while True:
            msg = recieve_message(conn)
            if msg is None or msg == DISCONNECT_MESSAGE:
                break #so this server dose not hold clients connected and if the client doesn't send any messages it disconnects them immidiately? can clients not keep being listening for the server to read other client's messages?
            broadcast(f"{nickname}: {msg}", exclude_conn=conn)
    except (ConnectionResetError, ConnectionAbortedError):
        pass#why doese the connection has to be reset or aborted by itself? an we not keep a thread(like tcp connection) that keeps connected to the port/server once the connection is done and keep listening or waiting for the client to be reconnected to the same thread?i don't know how to explain it, f.e. his wifi goese off for a minute, server messages connection if offline but as he gains his wifi connection he can continue thae same connection and the server informs him that he is on
    finally:
        with clients_lock:
            nickname = clients.pop(conn, None)
        
        if nickname:
            broadcast(f"{nickname} left the chat.")
        
        conn.close()
        print(f"[DISCONNECTED]{addr}")
#========
#server loop
#========

def start():
    server.listen()
    print(f"[LISTENING]server listening on {HOST}:{PORT}")
    
    while True:#why do we use while, why we just don't the put the conditions there?
        conn, addr = server.accept()
        thread = threading.Thread(
            target=handle_client,
            args=(conn,addr),
            daemon=True
        )
        thread.start()
        print(f"[ACTIVE CONNECTIONS]{threading.active_count()-1}")
        
print("[STARTING] server is starting...")
start()
        