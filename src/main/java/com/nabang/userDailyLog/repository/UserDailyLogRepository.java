package com.nabang.userDailyLog.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import com.nabang.userDailyLog.entity.UserDailyLog;

@Repository
public interface UserDailyLogRepository extends JpaRepository<UserDailyLog, Long> {

}
