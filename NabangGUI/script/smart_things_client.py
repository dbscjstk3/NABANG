from PySide6.QtCore import QObject, Property, Signal, Slot, QAbstractListModel, Qt
import requests
import time

class SmartThingsClient(QAbstractListModel):
    patChanged = Signal(str)
    patEntryTimeChanged = Signal(int)
    invalidPat = Signal()
    devicesFetched = Signal()
    locationsFetched = Signal()
    roomsFetched = Signal()
    errorOccurred = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pat = ""
        self._patEntryTime = 0
        self._locations = []
        self._rooms = []
        self._devices = []

    @Property(str, notify=patChanged)
    def pat(self):
        return self._pat

    @pat.setter
    def pat(self, value):
        self._pat = value
        self._patEntryTime = int(time.time())
        self.patChanged.emit(value)
        self.patEntryTimeChanged.emit(self._patEntryTime)
        print(f"PAT updated, entry time: {self._patEntryTime}")

    @Property(int, notify=patEntryTimeChanged)
    def patEntryTime(self):
        return self._patEntryTime

    def rowCount(self, parent=None):
        return len(self._devices)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or index.row() >= len(self._devices):
            return None
        device = self._devices[index.row()]
        if role == Qt.DisplayRole:
            return device["label"]
        elif role == Qt.UserRole:
            return device["deviceId"]
        elif role == Qt.UserRole + 1:
            return device["capabilities"]
        elif role == Qt.UserRole + 2:
            return device["locationId"]
        elif role == Qt.UserRole + 3:
            return device["roomId"]
        return None

    def roleNames(self):
        return {
            Qt.DisplayRole: b"label",
            Qt.UserRole: b"deviceId",
            Qt.UserRole + 1: b"capabilities",
            Qt.UserRole + 2: b"locationId",
            Qt.UserRole + 3: b"roomId"
        }

    @Slot()
    def fetchLocations(self):
        if not self._pat:
            self.invalidPat.emit()
            return
        try:
            headers = {"Authorization": f"Bearer {self._pat}"}
            response = requests.get("https://api.smartthings.com/v1/locations", headers=headers)
            response.raise_for_status()
            self._locations = response.json().get("items", [])
            self.locationsFetched.emit()
            print("Locations fetched:", len(self._locations))
        except requests.exceptions.HTTPError as err:
            if err.response.status_code == 401:
                self.invalidPat.emit()
            else:
                self.errorOccurred.emit(str(err))
            print(f"Error fetching locations: {err}")

    @Slot(str)
    def fetchRooms(self, locationId):
        if not self._pat:
            self.invalidPat.emit()
            return
        try:
            headers = {"Authorization": f"Bearer {self._pat}"}
            response = requests.get(f"https://api.smartthings.com/v1/locations/{locationId}/rooms", headers=headers)
            response.raise_for_status()
            self._rooms = response.json().get("items", [])
            self.roomsFetched.emit()
            print("Rooms fetched for location", locationId, ":", len(self._rooms))
        except requests.exceptions.HTTPError as err:
            if err.response.status_code == 401:
                self.invalidPat.emit()
            else:
                self.errorOccurred.emit(str(err))
            print(f"Error fetching rooms: {err}")

    @Slot(str, str)
    def fetchDevices(self, locationId, roomId):
        if not self._pat:
            self.invalidPat.emit()
            return
        try:
            headers = {"Authorization": f"Bearer {self._pat}"}
            response = requests.get("https://api.smartthings.com/v1/devices", headers=headers)
            response.raise_for_status()
            devices = response.json().get("items", [])
            self._devices = [
                {
                    "locationId": d["locationId"],
                    "roomId": d.get("roomId", ""),
                    "deviceId": d["deviceId"],
                    "label": d["label"],
                    "capabilities": [c["id"] for c in d["components"][0]["capabilities"]]
                } for d in devices if d["locationId"] == locationId and (roomId == "All" or d.get("roomId") == roomId)
            ]
            self.beginResetModel()
            self.endResetModel()
            self.devicesFetched.emit()
            print("Devices fetched:", len(self._devices))
        except requests.exceptions.HTTPError as err:
            if err.response.status_code == 401:
                self.invalidPat.emit()
            else:
                self.errorOccurred.emit(str(err))
            print(f"Error fetching devices: {err}")

    @Slot()
    def getLocations(self):
        return self._locations

    @Slot()
    def getRooms(self):
        return self._rooms
