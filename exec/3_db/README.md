3-1. MySQL 덤프 생성/복원

생성
```
mysqldump -h127.0.0.1 -P3306 -uapp -p app > exec/3-db/mysql_dump.sql
```

복원(컨테이너 안/밖 공통)
```
mysql  -h127.0.0.1 -P3306 -uapp -p app < exec/3-db/mysql_dump.sql
```

3-2. Mongo(선택)

생성
```
mongodump --db app --out exec/3-db/mongo
```

복원
```
mongorestore --db app exec/3-db/mongo/app
```