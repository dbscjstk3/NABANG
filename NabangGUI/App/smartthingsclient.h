#pragma once
#include <QObject>
#include <QNetworkAccessManager>
#include <QAbstractListModel>

class SmartThingsClient : public QAbstractListModel {
    Q_OBJECT
    Q_PROPERTY(QString houseId READ houseId WRITE setHouseId NOTIFY houseIdChanged)
    Q_PROPERTY(QString roomId READ roomId WRITE setRoomId NOTIFY roomIdChanged)

public:
    explicit SmartThingsClient(QObject *parent = nullptr);

    // QAbstractListModel implementation
    int rowCount(const QModelIndex &parent = QModelIndex()) const override;
    QVariant data(const QModelIndex &index, int role = Qt::DisplayRole) const override;
    QHash<int, QByteArray> roleNames() const override;

    QString houseId() const { return m_houseId; }
    void setHouseId(const QString &houseId);
    QString roomId() const { return m_roomId; }
    void setRoomId(const QString &roomId);

    Q_INVOKABLE void fetchDevices();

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
    QList<QVariantMap> m_devices; // Store device data
    QString m_token = qgetenv("00b3f8de-6463-4b9f-b50a-5da02f2871fb"); // Replace with your PAT
};
