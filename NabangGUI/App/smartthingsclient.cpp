#include "smartthingsclient.h"
#include <QNetworkReply>
#include <QJsonDocument>
#include <QJsonArray>
#include <QJsonObject>
#include <QDebug>

SmartThingsClient::SmartThingsClient(QObject *parent) : QAbstractListModel(parent) {
    m_token = qgetenv("1bd06a42-c16e-42e4-821a-6d4a69c66afc");
    if (m_token.isEmpty()) {
        qDebug() << "Warning: SMARTTHINGS_TOKEN not set";
    }
}

int SmartThingsClient::rowCount(const QModelIndex &parent) const {
    Q_UNUSED(parent);
    return m_devices.size();
}

QVariant SmartThingsClient::data(const QModelIndex &index, int role) const {
    if (!index.isValid() || index.row() >= m_devices.size())
        return QVariant();

    const QVariantMap &device = m_devices[index.row()];
    switch (role) {
    case Qt::DisplayRole:
        return device["label"].toString();
    case Qt::UserRole:
        return device["deviceId"].toString();
    case Qt::UserRole + 1:
        return device["capabilities"].toStringList();
    }
    return QVariant();
}

QHash<int, QByteArray> SmartThingsClient::roleNames() const {
    QHash<int, QByteArray> roles;
    roles[Qt::DisplayRole] = "name";
    roles[Qt::UserRole] = "deviceId";
    roles[Qt::UserRole + 1] = "capabilities";
    return roles;
}

void SmartThingsClient::setHouseId(const QString &houseId) {
    if (m_houseId != houseId) {
        m_houseId = houseId;
        emit houseIdChanged();
        fetchDevices();
    }
}

void SmartThingsClient::setRoomId(const QString &roomId) {
    if (m_roomId != roomId) {
        m_roomId = roomId;
        emit roomIdChanged();
        fetchDevices();
    }
}

void SmartThingsClient::fetchDevices() {
    if (m_token.isEmpty()) {
        emit errorOccurred("No SmartThings token provided");
        return;
    }
    QNetworkRequest request(QUrl("https://api.smartthings.com/v1/devices"));
    request.setHeader(QNetworkRequest::ContentTypeHeader, "application/json");
    request.setRawHeader("Authorization", QString("Bearer %1").arg(m_token).toUtf8());

    QNetworkReply *reply = m_networkManager.get(request);
    connect(reply, &QNetworkReply::finished, this, [=]() {
        if (reply->error() == QNetworkReply::NoError) {
            QJsonDocument doc = QJsonDocument::fromJson(reply->readAll());
            QJsonObject obj = doc.object();
            QJsonArray devices = obj["items"].toArray();
            processDevicesReply(devices);
            emit devicesFetched();
        } else {
            emit errorOccurred(reply->errorString());
            qDebug() << "Error fetching devices:" << reply->errorString();
        }
        reply->deleteLater();
    });
}

void SmartThingsClient::processDevicesReply(const QJsonArray &devices) {
    m_devices.clear();
    for (const QJsonValue &value : devices) {
        QJsonObject device = value.toObject();
        QString locationId = device["locationId"].toString();
        QString roomId = device["roomId"].toString("");
        if (locationId == m_houseId && (m_roomId == "All" || m_roomId.isEmpty() || roomId == m_roomId)) {
            QVariantMap deviceData;
            deviceData["label"] = device["label"].toString();
            deviceData["deviceId"] = device["deviceId"].toString();
            QJsonArray components = device["components"].toArray();
            QStringList capabilities;
            for (const QJsonValue &comp : components) {
                QJsonArray caps = comp.toObject()["capabilities"].toArray();
                for (const QJsonValue &cap : caps) {
                    capabilities << cap.toObject()["id"].toString();
                }
            }
            deviceData["capabilities"] = capabilities;
            m_devices.append(deviceData);
        }
    }
    beginResetModel();
    endResetModel();
    qDebug() << "Fetched" << m_devices.size() << "devices";
}

void SmartThingsClient::controlDevice(const QString &deviceId, const QString &capability, const QString &command, const QVariantMap &arguments) {
    QNetworkRequest request(QUrl("https://api.smartthings.com/v1/devices/" + deviceId + "/commands"));
    request.setHeader(QNetworkRequest::ContentTypeHeader, "application/json");
    request.setRawHeader("Authorization", QString("Bearer %1").arg(m_token).toUtf8());
    QJsonObject cmdObj;
    cmdObj["capability"] = capability;
    cmdObj["command"] = command;
    cmdObj["arguments"] = QJsonObject::fromVariantMap(arguments);
    QJsonArray commands = { cmdObj };
    QJsonDocument doc(commands);
    QNetworkReply *reply = m_networkManager.post(request, doc.toJson());
    connect(reply, &QNetworkReply::finished, this, [=]() {
        if (reply->error() == QNetworkReply::NoError) {
            qDebug() << "Device command sent successfully";
        } else {
            emit errorOccurred(reply->errorString());
        }
        reply->deleteLater();
    });
}
