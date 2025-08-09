package com.nabang.userTier.entity;

import com.nabang.userTier.constant.Tier;
import jakarta.persistence.*;
import lombok.*;

@Entity
@Table(name = "user_tier",
    uniqueConstraints = @UniqueConstraint(name = "uk_user_tier", columnNames = "user_id"))
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@AllArgsConstructor
@Builder
public class UserTier {

    @Id
    @Column(name = "user_id", nullable = false)
    private Long userId;

    @Column(name = "nickname", nullable = false)
    private String nickname;

    @Enumerated(EnumType.STRING)
    @Column(name = "tier", nullable = false)
    @Builder.Default
    private Tier tier = Tier.EGG;

    @Column(name = "pure_study_time", nullable = false)
    @Builder.Default
    private Integer pureStudyTime = 0; // 누적 순공 시간(분 단위)

    @Column(name = "ex_point", nullable = false)
    @Builder.Default
    private Integer exPoint = 0; // 경험치
}
