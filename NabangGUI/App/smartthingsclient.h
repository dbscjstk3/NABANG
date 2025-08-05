#pragma once
#include <QtQml>
#include <QObject>
#include <QNetworkAccessManager>
#include <QAbstractListModel>
#include <QQmlEngine>

class SmartThingsClient : public QAbstractListModel {
    Q_OBJECT
    QML_ELEMENT
    QML_SINGLETON
    Q_PROPERTY(QString houseId READ houseId WRITE setHouseId NOTIFY houseIdChanged)
    Q_PROPERTY(QString roomId READ roomId WRITE setRoomId NOTIFY roomIdChanged)

public:
    static SmartThingsClient *create(QQmlEngine *, QJSEngine *) {
        static SmartThingsClient *instance = new SmartThingsClient();
        return instance;
    }

    explicit SmartThingsClient(QObject *parent = nullptr);

    int rowCount(const QModelIndex &parent = QModelIndex()) const override;
    QVariant data(const QModelIndex &index, int role = Qt::DisplayRole) const override;
    QHash<int, QByteArray> roleNames() const override;

    QString houseId() const { return m_houseId; }
    void setHouseId(const QString &houseId);
    QString roomId() const { return m_roomId; }
    void setRoomId(const QString &roomId);

    Q_INVOKABLE void fetchDevices();
    Q_INVOKABLE void controlDevice(const QString &deviceId, const QString &capability, const QString &command, const QVariantMap &arguments);

signals:
    void houseIdChanged();
    void roomIdChanged();
    void devicesFetched();
    void errorOccurred(const QString &error);

private:
    void processDevicesReply(const QJsonArray &devices);

    QNetworkAccessManager m_networkManager;
    QString m_houseId;
    QString m_roomId;
    QList<QVariantMap> m_devices;
    QString m_token;
};
