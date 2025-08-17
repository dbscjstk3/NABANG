from PySide6.QtCore import QObject, Property, Signal, Slot, QAbstractListModel, Qt, QStandardPaths
import requests
import time
import os

class SmartThingsClient(QAbstractListModel):
    patChanged = Signal(str)
    patEntryTimeChanged = Signal(int)
    invalidPat = Signal()
    devicesFetched = Signal()
    deviceListChanged = Signal()
    locationsFetched = Signal()
    roomsFetched = Signal()
    errorOccurred = Signal(str)
    deviceStatusChanged = Signal(str, str, dict)
    patValidChanged = Signal(bool)
    refreshEnabledChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pat = ""
        self._patEntryTime = 0
        self._locations = {}
        self._rooms = {}
        self._devices = []
        self._patValid = False
        self._lastDeviceUpdate = {}
        self._refreshEnabled = True
        self._currentDeviceId = None
        self._deviceFanModes = {}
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
            self.fetchLocations()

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
        self._locations.clear()
        self._rooms.clear()
        self._devices.clear()
        self._deviceFanModes.clear()
        self.fetchLocations()

    @Property(int, notify=patEntryTimeChanged)
    def patEntryTime(self):
        return self._patEntryTime

    @Property(bool, notify=patValidChanged)
    def patValid(self):
        return self._patValid

    @patValid.setter
    def patValid(self, value):
        if self._patValid != value:
            self._patValid = value
            self.patValidChanged.emit(value)

    @Property(bool, notify=refreshEnabledChanged)
    def refreshEnabled(self):
        return self._refreshEnabled

    @refreshEnabled.setter
    def refreshEnabled(self, value):
        if self._refreshEnabled != value:
            self._refreshEnabled = value
            self.refreshEnabledChanged.emit()
            print(f"Refresh enabled: {value}")

    @Slot(str)
    def setCurrentDeviceId(self, deviceId):
        self._currentDeviceId = deviceId
        print(f"Current device ID set to: {deviceId}")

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
        elif role == Qt.UserRole + 6:
            return device["lastUpdateTime"]
        elif role == Qt.UserRole + 7:
            return device["type"]
        elif role == Qt.UserRole + 8:
            return device["categories"]
        elif role == Qt.UserRole + 9:
            return self._deviceFanModes.get(device["deviceId"], [])
        return None

    def roleNames(self):
        return {
            Qt.DisplayRole: b"label",
            Qt.UserRole: b"deviceId",
            Qt.UserRole + 1: b"capabilities",
            Qt.UserRole + 2: b"locationId",
            Qt.UserRole + 3: b"roomId",
            Qt.UserRole + 4: b"status",
            Qt.UserRole + 5: b"attributes",
            Qt.UserRole + 6: b"lastUpdateTime",
            Qt.UserRole + 7: b"type",
            Qt.UserRole + 8: b"categories",
            Qt.UserRole + 9: b"fanModes"
        }

    @Property(list, notify=locationsFetched)
    def locations(self):
        return list(self._locations.values())

    @Property(list, notify=roomsFetched)
    def rooms(self):
        return list(self._rooms.get(self._currentLocationId, []))

    @Slot()
    def fetchLocations(self):
        if not self._pat:
            self.invalidPat.emit()
            self.patValid = False
            return
        if self._locations:
            self.locationsFetched.emit()
            return
        try:
            headers = {"Authorization": f"Bearer {self._pat}"}
            response = requests.get("https://api.smartthings.com/v1/locations", headers=headers)
            response.raise_for_status()
            for loc in response.json().get("items", []):
                self._locations[loc["locationId"]] = {"name": loc["name"], "locationId": loc["locationId"]}
            self.locationsFetched.emit()
            print(f"Locations fetched: {len(self._locations)}")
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
        if locationId in self._rooms and self._rooms[locationId]:
            self.roomsFetched.emit()
            return
        try:
            headers = {"Authorization": f"Bearer {self._pat}"}
            response = requests.get(f"https://api.smartthings.com/v1/locations/{locationId}/rooms", headers=headers)
            response.raise_for_status()
            self._rooms[locationId] = response.json().get("items", [])
            self.roomsFetched.emit()
            print("Rooms fetched for location", locationId, ":", len(self._rooms[locationId]))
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
        if not self._refreshEnabled:
            print("Device fetch skipped: refresh disabled")
            return
        try:
            headers = {"Authorization": f"Bearer {self._pat}"}
            current_time = int(time.time())
            old_device_ids = {d["deviceId"] for d in self._devices}
            if current_time - self._lastDeviceUpdate.get(locationId + roomId, 0) > 5:
                self._currentLocationId = locationId
                response = requests.get(f"https://api.smartthings.com/v1/devices?locationId={locationId}" + (f"&roomId={roomId}" if roomId != "All" else ""), headers=headers)
                response.raise_for_status()
                devices = response.json().get("items", [])
                self._devices = []
                for d in devices:
                    if roomId == "All" or d.get("roomId") == roomId:
                        categories = []
                        if "components" in d and d["components"]:
                            comp_cats = d["components"][0].get("categories", [])
                            if comp_cats:
                                categories = [cat.get("name", "") for cat in comp_cats if "name" in cat]
                        device_entry = {
                            "locationId": d["locationId"],
                            "roomId": d.get("roomId", ""),
                            "deviceId": d["deviceId"],
                            "label": d["label"],
                            "capabilities": [c["id"] for c in d["components"][0]["capabilities"]],
                            "status": "unknown",
                            "attributes": {},
                            "lastUpdateTime": 0,
                            "type": d.get("type", "PHYSICAL"),
                            "categories": categories
                        }
                        self._devices.append(device_entry)
                        if "airConditionerFanMode" in device_entry["capabilities"]:
                            self._fetchFanModes(device_entry["deviceId"])
                self._lastDeviceUpdate[locationId + roomId] = current_time
                print(f"Device list fetched for location {locationId}, room {roomId}")
                new_device_ids = {d["deviceId"] for d in self._devices}
                if old_device_ids != new_device_ids:
                    print("Device list changed, emitting signal")
                    self.deviceListChanged.emit()

            for device in self._devices:
                device_id = device["deviceId"]
                if device_id == self._currentDeviceId:
                    print(f"Skipping status update for current device: {device_id}")
                    continue
                if current_time - self._lastDeviceUpdate.get(device_id, 0) > 5:
                    self._updateDeviceStatus(device_id, headers)
            self.beginResetModel()
            self.endResetModel()
            self.devicesFetched.emit()
            print(f"Devices fetched: {len(self._devices)}")
        except requests.exceptions.HTTPError as err:
            if err.response.status_code == 401:
                self.invalidPat.emit()
            else:
                self.errorOccurred.emit(str(err))
            print(f"Error fetching devices: {err}")

    def _fetchFanModes(self, deviceId):
        try:
            headers = {"Authorization": f"Bearer {self._pat}"}
            response = requests.get(f"https://api.smartthings.com/v1/devices/{deviceId}/components/main/capabilities/airConditionerFanMode/status", headers=headers)
            response.raise_for_status()
            fan_data = response.json()
            fan_modes = fan_data.get("supportedAcFanModes", {}).get("value", [])
            self._deviceFanModes[deviceId] = fan_modes if fan_modes else ["auto", "low", "medium", "high", "sleep"]
            print(f"Fan modes for {deviceId}: {self._deviceFanModes[deviceId]}")
        except requests.exceptions.HTTPError as err:
            print(f"Error fetching fan modes for {deviceId}: {err}")
            self._deviceFanModes[deviceId] = ["auto", "low", "medium", "high", "sleep"]

    def _updateDeviceStatus(self, deviceId, headers):
        try:
            status_response = requests.get(f"https://api.smartthings.com/v1/devices/{deviceId}/status", headers=headers)
            status_response.raise_for_status()
            status_data = status_response.json()
            health_response = requests.get(f"https://api.smartthings.com/v1/devices/{deviceId}/health", headers=headers)
            health_response.raise_for_status()
            health_data = health_response.json()
            for device in self._devices:
                if device["deviceId"] == deviceId:
                    old_status = device["status"]
                    old_attributes = device["attributes"].copy()
                    device["status"] = self._determineStatus(device, status_data, health_data)
                    device["attributes"] = self._extractAttributes(status_data)
                    device["lastUpdateTime"] = self._getLatestTimestamp(status_data)
                    self._lastDeviceUpdate[deviceId] = int(time.time())
                    print(f"Updated device {device['label']}: status={device['status']}, switch={device['attributes'].get('switch', 'unknown')}")
                    if old_status != device["status"] or old_attributes != device["attributes"]:
                        self.dataChanged.emit(self.index(self._devices.index(device), 0), self.index(self._devices.index(device), 0), [Qt.UserRole + 4, Qt.UserRole + 5])
                        self.deviceStatusChanged.emit(deviceId, device["status"], device["attributes"])
                    break
        except requests.exceptions.HTTPError as err:
            print(f"Error updating device status {deviceId}: {err}")
            self.errorOccurred.emit(str(err))

    @Slot(str)
    def fetchDeviceStatus(self, deviceId):
        if not self._pat:
            self.invalidPat.emit()
            return
        if not self._refreshEnabled or deviceId == self._currentDeviceId:
            print(f"Device status fetch skipped for {deviceId}: refresh disabled or current device")
            return
        headers = {"Authorization": f"Bearer {self._pat}"}
        self._updateDeviceStatus(deviceId, headers)

    def _determineStatus(self, device, status_data, health_data):
        if health_data.get("state") == "ONLINE":
            return "online"
        return "offline"

    def _extractAttributes(self, status_data):
        attributes = {}
        main = status_data.get("components", {}).get("main", {})
        if "switch" in main:
            attributes["switch"] = main["switch"].get("switch", {}).get("value", "off")
        if "switchLevel" in main:
            attributes["level"] = main["switchLevel"].get("level", {}).get("value", 0)
        if "airConditionerFanMode" in main:
            attributes["fanMode"] = main["airConditionerFanMode"].get("fanMode", {}).get("value", "auto")
        if "samsungce.airQualityHealthConcern" in main:
            attributes["airQuality"] = main["samsungce.airQualityHealthConcern"].get("airQualityHealthConcern", {}).get("value", "unknown")
        if status_data.get("status") == "offline":
            attributes["switch"] = "unknown"
        return attributes

    def _getLatestTimestamp(self, status_data):
        latest = 0
        for comp in status_data.get("components", {}).values():
            for cap_key in comp:
                if isinstance(comp[cap_key], dict):
                    for attr in comp[cap_key]:
                        if isinstance(comp[cap_key][attr], dict) and "timestamp" in comp[cap_key][attr]:
                            ts = self._parseTimestamp(comp[cap_key][attr]["timestamp"])
                            if ts > latest:
                                latest = ts
        return latest

    def _parseTimestamp(self, timestamp_str):
        try:
            return time.mktime(time.strptime(timestamp_str, "%Y-%m-%dT%H:%M:%S.%fZ"))
        except ValueError:
            return 0

    @Slot(str, str, str, str, list)
    def sendCommand(self, deviceId, component, capability, value, arguments):
        if not self._pat:
            self.invalidPat.emit()
            return
        try:
            headers = {"Authorization": f"Bearer {self._pat}"}
            payload = {"commands": [{"component": component, "capability": capability, "command": value, "arguments": arguments}]}
            response = requests.post(f"https://api.smartthings.com/v1/devices/{deviceId}/commands", headers=headers, json=payload)
            response.raise_for_status()
            print(f"Command sent for the component {component}: {capability} = {value} ({arguments}) for device {deviceId}")
            if deviceId != self._currentDeviceId:
                self.fetchDeviceStatus(deviceId)
        except requests.exceptions.HTTPError as err:
            if err.response.status_code == 401:
                self.invalidPat.emit()
            elif err.response.status_code == 409:
                self.errorOccurred.emit("ConflictError: invalid device state")
                self._setDeviceStatus(deviceId, "offline")
            else:
                self.errorOccurred.emit(str(err))
            print(f"Error sending command: {err}")

    def _setDeviceStatus(self, deviceId, status):
        for device in self._devices:
            if device["deviceId"] == deviceId:
                device["status"] = status
                if status == "offline":
                    device["attributes"]["switch"] = "unknown"
                self.dataChanged.emit(self.index(self._devices.index(device), 0), self.index(self._devices.index(device), 0), [Qt.UserRole + 4, Qt.UserRole + 5])
                self.deviceStatusChanged.emit(deviceId, status, device["attributes"])
                break

    @Slot()
    def getLocations(self):
        return list(self._locations.values())

    @Slot(str)
    def getRooms(self, locationId):
        return self._rooms.get(locationId, [])

    @Slot(str, result='QVariant')
    def getFanModes(self, deviceId):
        return self._deviceFanModes.get(deviceId, ["auto", "low", "medium", "high", "quiet"])

    @Slot(str, result='QVariant')
    def getAirQuality(self, deviceId):
        for device in self._devices:
            if device["deviceId"] == deviceId:
                return device["attributes"].get("airQuality", "unknown")
        return "unknown"

    @Slot(str, result='QVariant')
    def getSwitchState(self, deviceId):
        for device in self._devices:
            if device["deviceId"] == deviceId:
                return device["attributes"].get("switch", "off")
        return "off"
