<template>
  <div class="chat-view">
    <ChatWindow ref="chatWindowRef" />
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import ChatWindow from '@/components/ChatWindow.vue'

const chatWindowRef = ref<InstanceType<typeof ChatWindow>>()
</script>

<style scoped>
.chat-view {
  height: 100vh;
  width: 100vw;
  display: flex;
  flex-direction: column;
}
</style>