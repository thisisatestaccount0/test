import { ref, nextTick, computed } from 'vue'
import type { Message, ChatState, ChatStreamChunk, UseChatStreamOptions } from '@/types/chat'

export function useChatStream(options: UseChatStreamOptions = {}) {
  const {
    apiUrl = '/api/chat',
    onError,
    onStart,
    onEnd
  } = options

  const state = ref<ChatState>({
    messages: [],
    isLoading: false,
    error: null,
    isStreaming: false
  })

  const abortController = ref<AbortController | null>(null)

  const generateMessageId = () => {
    return `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
  }

  const addUserMessage = (content: string) => {
    const message: Message = {
      id: generateMessageId(),
      role: 'user',
      content: content.trim(),
      timestamp: Date.now()
    }
    state.value.messages.push(message)
    return message
  }

  const parseStreamChunk = (chunk: string): ChatStreamChunk | null => {
    try {
      const lines = chunk.split('\n').filter(line => line.trim())
      const data: ChatStreamChunk = {}

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const jsonStr = line.slice(6)
          if (jsonStr === '[DONE]') {
            return { done: true }
          }
          const parsed = JSON.parse(jsonStr)
          Object.assign(data, parsed)
        }
      }

      return data
    } catch (error) {
      console.error('Error parsing stream chunk:', error)
      return null
    }
  }

  const sendMessage = async (content: string) => {
    if (!content.trim()) {
      return
    }

    // Reset state
    state.value.error = null

    // Add user message
    addUserMessage(content)

    // Create assistant message placeholder
    const assistantMessage: Message = {
      id: generateMessageId(),
      role: 'assistant',
      content: '',
      timestamp: Date.now()
    }
    state.value.messages.push(assistantMessage)

    // Setup abort controller
    abortController.value = new AbortController()

    try {
      state.value.isLoading = true
      state.value.isStreaming = true
      onStart?.()

      const response = await fetch(apiUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          messages: state.value.messages.slice(0, -1) // Exclude the empty assistant message
        }),
        signal: abortController.value.signal
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const reader = response.body?.getReader()
      const decoder = new TextDecoder()

      if (!reader) {
        throw new Error('Response body is not readable')
      }

      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        
        if (done) {
          break
        }

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || '' // Keep incomplete line in buffer

        for (const line of lines) {
          const chunk = parseStreamChunk(line)
          
          if (chunk) {
            if (chunk.done) {
              state.value.isStreaming = false
              onEnd?.()
              break
            }

            if (chunk.content) {
              assistantMessage.content += chunk.content
              // Scroll to bottom after content update
              await nextTick()
            }
          }
        }
      }

      // Process any remaining buffer
      if (buffer.trim()) {
        const chunk = parseStreamChunk(buffer)
        if (chunk?.content) {
          assistantMessage.content += chunk.content
        }
      }

    } catch (error) {
      console.error('Chat stream error:', error)
      
      // Remove empty assistant message on error
      if (assistantMessage.content === '') {
        state.value.messages = state.value.messages.filter(msg => msg.id !== assistantMessage.id)
      }

      const errorMessage = error instanceof Error ? error.message : 'Unknown error occurred'
      state.value.error = errorMessage
      onError?.(error instanceof Error ? error : new Error(errorMessage))
    } finally {
      state.value.isLoading = false
      state.value.isStreaming = false
      abortController.value = null
      onEnd?.()
    }
  }

  const stopStreaming = () => {
    if (abortController.value) {
      abortController.value.abort()
      abortController.value = null
    }
    state.value.isStreaming = false
    state.value.isLoading = false
  }

  const clearMessages = () => {
    state.value.messages = []
    state.value.error = null
  }

  return {
    state,
    sendMessage,
    stopStreaming,
    clearMessages,
    isLoading: computed(() => state.value.isLoading),
    isStreaming: computed(() => state.value.isStreaming),
    messages: computed(() => state.value.messages),
    error: computed(() => state.value.error)
  }
}