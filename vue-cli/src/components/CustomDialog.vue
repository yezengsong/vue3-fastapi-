<script setup lang="js">
import { ref, watch } from 'vue'

const props = defineProps({
  modelValue: Boolean,
  title: String,
  message: String,
  confirmText: {
    type: String,
    default: '确认'
  },
  cancelText: {
    type: String,
    default: '取消'
  },
  confirmColor: {
    type: String,
    default: 'negative'
  }
})

const emit = defineEmits(['update:modelValue', 'confirm', 'cancel'])

const showDialog = ref(props.modelValue)

watch(() => props.modelValue, (newVal) => {
  showDialog.value = newVal
})

const onConfirm = () => {
  showDialog.value = false
  emit('confirm')
  emit('update:modelValue', false)
}

const onCancel = () => {
  showDialog.value = false
  emit('cancel')
  emit('update:modelValue', false)
}
</script>

<template>
  <div v-if="showDialog" class="custom-dialog-overlay">
    <div class="custom-dialog">
      <div class="custom-dialog-title">{{ title }}</div>
      <div class="custom-dialog-message">{{ message }}</div>
      <div class="custom-dialog-actions">
        <button
          class="custom-dialog-btn cancel-btn"
          @click="onCancel"
        >
          {{ cancelText }}
        </button>
        <button
          :class="['custom-dialog-btn', 'confirm-btn', `confirm-btn-${confirmColor}`]"
          @click="onConfirm"
        >
          {{ confirmText }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.custom-dialog-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  animation: fadeIn 0.2s ease-out;
}

.custom-dialog {
  background: white;
  border-radius: 8px;
  width: 85%;
  max-width: 320px;
  overflow: hidden;
  animation: slideIn 0.3s ease-out;
}

.custom-dialog-title {
  padding: 20px 16px 10px;
  font-size: 18px;
  font-weight: 600;
  color: #333;
  text-align: center;
}

.custom-dialog-message {
  padding: 10px 16px 20px;
  font-size: 14px;
  line-height: 1.6;
  color: #666;
  text-align: center;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.custom-dialog-actions {
  display: flex;
  border-top: 1px solid #e0e0e0;
}

.custom-dialog-btn {
  flex: 1;
  padding: 14px;
  border: none;
  background: none;
  font-size: 15px;
  cursor: pointer;
  transition: background-color 0.2s;
}

.custom-dialog-btn:active {
  background-color: #f5f5f5;
}

.cancel-btn {
  color: #666;
  border-right: 1px solid #e0e0e0;
}

.confirm-btn {
  color: white;
  font-weight: 500;
}

.confirm-btn-negative {
  background-color: #C10015;
}

.confirm-btn-negative:active {
  background-color: #a30012;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@keyframes slideIn {
  from {
    transform: scale(0.9);
    opacity: 0;
  }
  to {
    transform: scale(1);
    opacity: 1;
  }
}
</style>
