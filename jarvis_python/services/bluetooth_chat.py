class BluetoothChat:
    def __init__(self):
        self.connected = []

    def scan(self):
        return []

    def connect(self, device):
        self.connected.append(device)
        return True

    def send(self, device, msg):
        return True

    def conference(self, devices, msg):
        for d in devices:
            self.send(d, msg)