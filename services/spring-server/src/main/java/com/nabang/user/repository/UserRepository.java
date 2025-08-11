package com.nabang.user.repository;

import com.nabang.user.entity.User;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.Collection;
import java.util.List;
import java.util.Optional;

public interface UserRepository extends JpaRepository<User, Long> {

    Optional<User> findByEmail(String email);

    Optional<User> findByNickname(String nickname);

    Optional<User> findByUserId(Long userId);

    @Query("SELECT u.nickname FROM User u WHERE u.userId = :userId")
    String findNicknameByUserId(@Param("userId") Long userId);

    // 기존 단건 조회가 있으면 두고,
    // ★ 배치 조회 (userId IN)
    @Query("""
        select u.userId as userId, u.nickname as nickname
        from User u
        where u.userId in :ids
    """)
    List<UserIdNickname> findNicknamesByUserIdIn(@Param("ids") Collection<Long> ids);

}

