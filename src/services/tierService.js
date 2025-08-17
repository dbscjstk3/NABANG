// services/tierService.js
import api from './api.js';

export default {
    async getMyTier () {
        const res = await api.get('/tier/me')
        console.log('[tier/me raw]', res.data)
        const d = res?.data?.data ?? res?.data ?? {}   // ApiResponse{ data: {...} } 대응
    
        // 키 정규화 (camel/snake/대안 모두 흡수)
        const tier           = d.tier ?? d.tierCode ?? d.Tier ?? 'EGG'
        const exPoint        = d.exPoint ?? d.exp ?? d.ex_point ?? 0
        const pureStudyTime  = d.pureStudyTime ?? d.pure_study_time ?? 0
    
        return { tier, exPoint, pureStudyTime }
      }
}