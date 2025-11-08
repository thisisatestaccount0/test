<template>
  <div class="chat-container">
    <!-- Messages Area -->
    <div ref="messagesContainer" class="chat-messages">
      <!-- Error Display -->
      <div v-if="error" class="error-message">
        <el-alert
          :title="error"
          type="error"
          show-icon
          :closable="true"
          @close="clearError"
        />
      </div>

      <!-- Messages -->
      <div
        v-for="message in messages"
        :key="message.id"
        :class="['message', message.role]"
      >
        <div class="message-avatar">
          {{ message.role === 'user' ? 'U' : 'A' }}
        </div>
        <div class="message-content">
          <div v-if="message.role === 'assistant' && isStreaming && message.id === lastAssistantMessageId">
            {{ message.content }}
            <span class="typing-cursor">|</span>
          </div>
          <div v-else>
            {{ message.content }}
          </div>
        </div>
      </div>

      <!-- Loading Indicator -->
      <div v-if="isLoading && !isStreaming" class="loading-indicator">
        <el-icon class="is-loading">
          <Loading />
        </el-icon>
        <span>Thinking...</span>
      </div>
    </div>

    <!-- Input Form -->
    <div class="chat-input-container">
      <el-form @submit.prevent="handleSubmit" class="input-form">
        <div class="input-wrapper">
          <el-input
            v-model="inputMessage"
            type="textarea"
            :rows="1"
            :autosize="{ minRows: 1, maxRows: 4 }"
            placeholder="Type your message..."
            :disabled="isLoading"
            @keydown.enter.exact.prevent="handleSubmit"
            @keydown.enter.shift.exact="handleShiftEnter"
            resize="none"
          />
        </div>
        
        <el-button
          type="primary"
          :loading="isLoading"
          :disabled="!inputMessage.trim() || isLoading"
          @click="handleSubmit"
          :aria-label="isLoading ? 'Sending message' : 'Send message'"
        >
          <el-icon v-if="!isLoading">
            <Promotion />
          </el-icon>
          Send
        </el-button>

        <el-button
          v-if="isStreaming"
          type="danger"
          :icon="CloseBold"
          @click="stopStreaming"
          aria-label="Stop generation"
        >
          Stop
        </el-button>
      </el-form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, watch, onMounted } from 'vue'
import { Loading, Promotion, CloseBold } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useChatStream } from '@/composables/useChatStream'

const {
  messages,
  isLoading,
  isStreaming,
  error,
  sendMessage,
  stopStreaming,
  clearMessages
} = useChatStream({
  apiUrl: (import.meta.env.VITE_API_URL as string) || '/api/chat',
  onError: (err) => {
    ElMessage.error(`Chat error: ${err.message}`)
  }
})

const inputMessage = ref('')
const messagesContainer = ref<HTMLElement>()

// Computed properties
const lastAssistantMessageId = computed(() => {
  const assistantMessages = messages.value.filter(msg => msg.role === 'assistant')
  return assistantMessages.length > 0 ? assistantMessages[assistantMessages.length - 1].id : null
})

// Methods
const handleSubmit = async () => {
  if (!inputMessage.value.trim() || isLoading) {
    return
  }

  const messageToSend = inputMessage.value.trim()
  inputMessage.value = ''

  try {
    await sendMessage(messageToSend)
    await scrollToBottom()
  } catch (error) {
    console.error('Error sending message:', error)
  }
}

const handleShiftEnter = () => {
  // Allow default behavior for shift+enter (new line)
  nextTick(() => {
    scrollToBottom()
  })
}

const clearError = () => {
  // Error clearing is handled by the composable
}

const scrollToBottom = async () => {
  await nextTick()
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

// Watch for new messages and scroll to bottom
watch(messages, () => {
  scrollToBottom()
}, { deep: true })

// Watch for streaming state changes
watch(() => isStreaming, () => {
  scrollToBottom()
})

// Auto-focus input on mount
onMounted(() => {
  const inputElement = document.querySelector('.el-textarea__inner') as HTMLTextAreaElement
  if (inputElement) {
    inputElement.focus()
  }
})

// Expose methods for parent components if needed
defineExpose({
  clearMessages,
  scrollToBottom
})
</script>

<style scoped>
.typing-cursor {
  animation: blink 1s infinite;
  color: #409eff;
  font-weight: bold;
}

@keyframes blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}

.input-form {
  max-width: 100%;
}

.input-wrapper {
  flex: 1;
}

:deep(.el-textarea__inner) {
  resize: none;
  border-radius: 8px;
  border: 1px solid var(--border-color);
  transition: border-color 0.2s;
}

:deep(.el-textarea__inner:focus) {
  border-color: var(--primary-color);
}

:deep(.el-button) {
  border-radius: 8px;
  height: auto;
  min-height: 32px;
  padding: 8px 16px;
}

:deep(.el-alert) {
  border-radius: 8px;
}
</style>