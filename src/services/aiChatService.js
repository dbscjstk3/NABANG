// AI 챗봇 API 서비스

const API_BASE_URL = 'http://i13a101.p.ssafy.io/api/fastapi'

export class AIChatService {
  /**
   * OpenAI API를 통해 AI 응답을 가져옵니다
   * @param {string} message - 사용자 메시지
   * @returns {Promise<string>} AI 응답
   */
  static async sendMessage(message) {
    try {
      const response = await fetch(`${API_BASE_URL}/test/openai`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message })
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const data = await response.json()
      
      if (data.success) {
        return data.response
      } else {
        throw new Error(data.error || 'API 호출 실패')
      }
    } catch (error) {
      console.error('AI Chat API 호출 에러:', error)
      
      // 네트워크 에러인 경우
      if (error.name === 'TypeError' && error.message.includes('fetch')) {
        return '서버에 연결할 수 없습니다. 네트워크 연결을 확인해주세요.'
      }
      
      // 기타 에러
      return '죄송합니다. 일시적인 오류가 발생했습니다. 잠시 후 다시 시도해주세요.'
    }
  }

  /**
   * 학습 관련 맞춤형 프롬프트를 생성합니다
   * @param {string} message - 원본 메시지
   * @param {Object} userContext - 사용자 컨텍스트 (공부시간, 목표 등)
   * @returns {string} 향상된 프롬프트
   */
  static enhancePromptForStudy(message, userContext = {}) {
    const context = `당신은 친근하고 도움이 되는 AI 학습 코치입니다. 

사용자의 현재 학습 상황:
- 오늘 공부 시간: ${userContext.dailyStudyTime || '정보 없음'}
- 일일 목표: ${userContext.dailyTarget || '정보 없음'}  
- 주간 공부 시간: ${userContext.weeklyStudyTime || '정보 없음'}
- 현재 집중도: ${userContext.focus || '정보 없음'}

사용자의 질문에 대해 학습과 관련된 구체적이고 실용적인 조언을 제공해주세요.
답변은 친근하고 격려하는 톤으로, 한국어로 200자 내외로 간결하게 작성해주세요.

사용자 질문: ${message}`

    return context
  }
}

export default AIChatService