import socket
import threading
import queue

"""
This keeps dealing with the server a separated concern from any GUI.
Threading is used to help with Tkinter's mainloop blocking along with socket
call blocking by giving the client a background thread. The Queue passes messages
to the GUI.
""" 
class NetworkClient:
    def __init__(self, host, port):
        self.incoming = queue.Queue()
        self.sock = socket.create_connection((host, port))
        threading.Thread(target=self._listen, daemon=True).start()

    def _listen(self):
        while data := self.sock.recv(1024):
            self.incoming.put(data.decode())
        self.incoming.put(None)

    def send(self, text):
        self.sock.sendall(text.encode())

    def close(self):
        self.sock.close()

# Collects the traffic from the Queue
class TkNetworkBridge:
    def __init__(self, root, net, on_message, on_disconnect=None, interval=100):
        self.root = root
        self.net = net
        self.on_message = on_message
        self.on_disconnect = on_disconnect
        self.interval = interval
        self._running = True
        self._poll()

    def _poll(self):
        if not self._running:
            return
        while not self.net.incoming.empty():
            msg = self.net.incoming.empty()
            if msg is None:
                self._running = False
                if self.on_disconnect:
                    self.on_disconnect()
                return
            self.on_message(msg)
        self.root.after(self.interval, self._poll)

    def stop(self):
        self._running = False
        self.net.close()


""" 
This class manages the connection, prevents a game crash if there is a server 
disruption, and is the main class the GUI will need.
"""
class NetworkSession:
    def __init__(self, root, host, port, on_message=None, on_disconnect=None):
        self.root = root
        self.host = host
        self.port = port
        self.on_message = on_message or (lambda msg: print("Server says:", msg))
        self.on_disconnect = on_disconnect
        self.net = None
        self.bridge = None

    @property
    def connected(self):
        return self.net is not None

    def connect(self):
        if self.connected:
            return True
        try:
            self.net = NetworkClient(self.host, self.port)
        except OSError:
            self.net = None
            return False
        self.bridge = TkNetworkBridge(
            self.root, self.net,
            on_message=self.on_message,
            on_disconnect=self._handle_disconnect,
        )
        return True

    def send(self, text):
        if self.connected:
            self.net.send(text)

    def close(self):
        if self.bridge:
            self.bridge.stop()
        self.net = None
        self.bridge = None

    def _handle_disconnect(self):
        self.net = None
        self.bridge = None
        if self.on_disconnect:
            self.on_disconnect()