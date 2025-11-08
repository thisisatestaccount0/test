export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: number
}

export interface ChatState {
  messages: Message[]
  isLoading: boolean
  error: string | null
  isStreaming: boolean
}

export interface ChatResponse {
  id: string
  role: 'assistant'
  content: string
  done: boolean
}

export interface ChatStreamChunk {
  id?: string
  role?: string
  content?: string
  done?: boolean
}

export interface UseChatStreamOptions {
  apiUrl?: string
  onError?: (error: Error) => void
  onStart?: () => void
  onEnd?: () => void
}