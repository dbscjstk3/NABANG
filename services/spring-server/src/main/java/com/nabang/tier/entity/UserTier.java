package com.nabang.tier.entity;

import com.nabang.tier.constant.Tier;
import jakarta.persistence.*;
import lombok.*;

@Entity
@Table(name = "user_tier",
    uniqueConstraints = @UniqueConstraint(name = "uk_user_tier_user", columnNames = "user_id"))
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@AllArgsConstructor
@Builder
public class UserTier {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "id")
    private Long id;

    @Enumerated(EnumType.STRING)
    @Column(name = "tier", nullable = false)
    private Tier tier;

    @Column(name = "focus_time", nullable = false)
    private Integer focusTime; // 누적 순공 시간(분 단위)

    @Column(name = "point", nullable = false)
    private Integer point; // 미션 포인트
}
