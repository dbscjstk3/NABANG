// services/tierService.js
import api from './api.js';

export default {
  async getMyTier() {
    const { data } = await api.get('/tier/me');  // 인증 필수
    // 공통 래퍼(ApiResponse)면 data.data에 실제 payload 있을 수 있음
    return (data?.data) ?? data;
  }
}