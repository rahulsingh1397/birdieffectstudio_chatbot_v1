import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export interface ChatResponse {
  response: string
  conversation_id: string
  timestamp: string
  sources?: string[]
}

export const sendMessage = async (
  message: string,
  conversationId?: string
): Promise<ChatResponse> => {
  const response = await axios.post<ChatResponse>(`${API_BASE_URL}/chat`, {
    message,
    conversation_id: conversationId,
  })
  return response.data
}

export const resetConversation = async (conversationId: string): Promise<void> => {
  await axios.post(`${API_BASE_URL}/reset`, null, {
    params: { conversation_id: conversationId },
  })
}

export const getServices = async () => {
  const response = await axios.get(`${API_BASE_URL}/services`)
  return response.data
}

export const healthCheck = async () => {
  const response = await axios.get(`${API_BASE_URL}/health`)
  return response.data
}
