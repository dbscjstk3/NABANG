// docker/mongo-init.js

// 초기 데이터베이스 선택 (ENV에 MONGO_DATABASE로 설정한 값)
const dbName = process.env.MONGO_DATABASE || 'nabang';
const username = process.env.MONGO_USERNAME;
const password = process.env.MONGO_PASSWORD;

print(`-> Initializing MongoDB : ${dbName}`);

// 루트 사용자 생성 (이미 있다면 에러 무시)
try {
    db.getSiblingDB(dbName).createUser({
        user: username,
        pwd: password,
        roles: [
            { role: "readWrite", db: dbName },
            { role: "dbAdmin",   db: dbName }
        ]
    });
    print("✅ Created application user:", username);
} catch (e) {
    print("⚠️  Application user creation skipped:", e);
}

// TTL 인덱스 생성
const appDb = db.getSiblingDB(dbName);
try {
    appDb.sensor_data_raw.createIndex(
        { timestamp: 1 },
        { expireAfterSeconds: 7 * 24 * 3600 }   // 7일
    );
    appDb.hourly_summary.createIndex(
        { hour: 1 },
        { expireAfterSeconds: 30 * 24 * 3600 }  // 30일
    );
    appDb.daily_summary.createIndex(
        { date: 1 },
        { expireAfterSeconds: 365 * 24 * 3600 } // 1년
    );
    print("✅ TTL indexes created");
} catch (e) {
    print("⚠️  TTL index creation skipped:", e);
}
