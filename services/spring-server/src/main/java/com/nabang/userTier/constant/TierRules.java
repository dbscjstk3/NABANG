package com.nabang.userTier.constant;

public class TierRules {
    public static Tier computeTier(int exPoint) {
        if (exPoint < 100) return Tier.EGG;
        if (exPoint < 500) return Tier.CATERPILLAR;
        if (exPoint < 1500) return Tier.BUTTERFLY;
        if (exPoint < 3000) return Tier.MOTH;
        return Tier.QUEEN;
    }
}
