from PySide6.QtCore import QObject, Property, Signal, Slot, QAbstractListModel, Qt, QStandardPaths
import requests
import time
import os

class SmartThingsClient(QAbstractListModel):
    patChanged = Signal(str)
    patEntryTimeChanged = Signal(int)
    invalidPat = Signal()
    devicesFetched = Signal()
    locationsFetched = Signal()
    roomsFetched = Signal()
    errorOccurred = Signal(str)
    deviceStatusChanged = Signal(str, str, dict)
    patValidChanged = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pat = ""
        self._patEntryTime = 0
        self._locations = []
        self._rooms = []
        self._devices = []
        self._patValid = False
        data_dir = QStandardPaths.writableLocation(QStandardPaths.AppDataLocation)
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        pat_file = os.path.join(data_dir, "pat.txt")
        if os.path.exists(pat_file):
            with open(pat_file, "r") as f:
                self._pat = f.read().strip()
            self._patEntryTime = int(time.time())
            self.patChanged.emit(self._pat)
            self.patEntryTimeChanged.emit(self._patEntryTime)
            self.fetchLocations()  # Validate PAT on startup

    @Property(str, notify=patChanged)
    def pat(self):
        return self._pat

    @pat.setter
    def pat(self, value):
        self._pat = value
        self._patEntryTime = int(time.time())
        self.patChanged.emit(value)
        self.patEntryTimeChanged.emit(self._patEntryTime)
        data_dir = QStandardPaths.writableLocation(QStandardPaths.AppDataLocation)
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        pat_file = os.path.join(data_dir, "pat.txt")
        with open(pat_file, "w") as f:
            f.write(value)
        print(f"PAT updated, entry time: {self._patEntryTime}")
        self.fetchLocations()

    @Property(int, notify=patEntryTimeChanged)
    def patEntryTime(self):
        return self._patEntryTime

    @Property(bool, notify=patValidChanged)
    def patValid(self):
        return self._patValid

    @Property(list, notify=locationsFetched)
    def locations(self):
            return self._locations

    @Property(list, notify=roomsFetched)
    def rooms(self):
        return self._rooms

    @patValid.setter
    def patValid(self, value):
        if self._patValid != value:
            self._patValid = value
            self.patValidChanged.emit(value)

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
        elif role == Qt.UserRole + 4:
            return device["status"]
        elif role == Qt.UserRole + 5:
            return device["attributes"]
        return None

    def roleNames(self):
        return {
            Qt.DisplayRole: b"label",
            Qt.UserRole: b"deviceId",
            Qt.UserRole + 1: b"capabilities",
            Qt.UserRole + 2: b"locationId",
            Qt.UserRole + 3: b"roomId",
            Qt.UserRole + 4: b"status",
            Qt.UserRole + 5: b"attributes"
        }

    @Slot()
    def fetchLocations(self):
        if not self._pat:
            self.invalidPat.emit()
            self.patValid = False
            return
        try:
            headers = {"Authorization": f"Bearer {self._pat}"}
            response = requests.get("https://api.smartthings.com/v1/locations", headers=headers)
            response.raise_for_status()
            self._locations = response.json().get("items", [])
            self.locationsFetched.emit()
            print("Locations fetched:", len(self._locations))
            self.patValid = True
        except requests.exceptions.HTTPError as err:
            if err.response.status_code == 401:
                self.invalidPat.emit()
                self.patValid = False
            else:
                self.errorOccurred.emit(str(err))
                self.patValid = False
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
                    "capabilities": [c["id"] for c in d["components"][0]["capabilities"]],
                    "status": d.get("status", "offline"),
                    "attributes": {
                        "switch": d.get("components", [{}])[0].get("switch", {}).get("switch", {}).get("value", "off"),
                        "level": d.get("components", [{}])[0].get("switchLevel", {}).get("level", {}).get("value", 0),
                        "fanMode": d.get("components", [{}])[0].get("airConditionerFanMode", {}).get("fanMode", {}).get("value", "auto"),
                        "value": d.get("components", [{}])[0].get("samsungce.airQualityHealthConcern", {}).get("value", {}).get("value", "unknown")
                    }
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

    @Slot(str, str, str)
    def sendCommand(self, deviceId, capability, value):
        if not self._pat:
            self.invalidPat.emit()
            return
        try:
            headers = {"Authorization": f"Bearer {self._pat}"}
            payload = {"commands": [{"capability": capability, "command": value}]}
            response = requests.post(f"https://api.smartthings.com/v1/devices/{deviceId}/commands", headers=headers, json=payload)
            response.raise_for_status()
            print(f"Command sent: {capability} = {value} for device {deviceId}")
            self._updateDeviceStatus(deviceId, capability, value)
        except requests.exceptions.HTTPError as err:
            if err.response.status_code == 401:
                self.invalidPat.emit()
            else:
                self.errorOccurred.emit(str(err))
            print(f"Error sending command: {err}")

    def _updateDeviceStatus(self, deviceId, capability, value):
        for device in self._devices:
            if device["deviceId"] == deviceId:
                if "attributes" not in device:
                    device["attributes"] = {}
                device["attributes"][capability] = value
                self.deviceStatusChanged.emit(deviceId, device["status"], device["attributes"])
                break

    @Slot()
    def getLocations(self):
        return self._locations

    @Slot()
    def getRooms(self):
        return self._rooms

    @Slot()
    def pollDevices(self):
        if not self._pat:
            self.invalidPat.emit()
            return
        try:
            headers = {"Authorization": f"Bearer {self._pat}"}
            response = requests.get("https://api.smartthings.com/v1/devices", headers=headers)
            response.raise_for_status()
            devices = response.json().get("items", [])
            for device in self._devices:
                for api_device in devices:
                    if api_device["deviceId"] == device["deviceId"]:
                        device["status"] = api_device.get("status", "offline")
                        device["attributes"] = {
                            "switch": api_device.get("components", [{}])[0].get("switch", {}).get("switch", {}).get("value", "off"),
                            "level": api_device.get("components", [{}])[0].get("switchLevel", {}).get("level", {}).get("value", 0),
                            "fanMode": api_device.get("components", [{}])[0].get("airConditionerFanMode", {}).get("fanMode", {}).get("value", "auto"),
                            "value": api_device.get("components", [{}])[0].get("samsungce.airQualityHealthConcern", {}).get("value", {}).get("value", "unknown")
                        }
                        self.deviceStatusChanged.emit(device["deviceId"], device["status"], device["attributes"])
            self.beginResetModel()
            self.endResetModel()
            print("Devices polled:", len(self._devices))
        except requests.exceptions.HTTPError as err:
            if err.response.status_code == 401:
                self.invalidPat.emit()
            else:
                self.errorOccurred.emit(str(err))
            print(f"Error polling devices: {err}")
