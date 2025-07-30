package userDailyLog.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import userDailyLog.entity.UserDailyLog;

@Repository
public interface UserDailyLogRepository extends JpaRepository<UserDailyLog, Long> {

}
