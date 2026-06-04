<!--二次封装-->
<script setup lang="js">
import { imgUploadUrl, imageBaseUrl } from "@/store/basic-data";
import { useUserStore } from "@/store/user";
import imageCompression from "browser-image-compression";
import { showFail, showSuccess } from "@/utils/showMessages";
import { apiDeleteImageByPath } from "@/utils/apiUtils";
import { ref, watchEffect } from "vue";
import axios from 'axios';
import { QBtn, QImg } from 'quasar';

const userStore = useUserStore()
const headToken = {authorization: userStore.token}
const props = defineProps({
  needCompression: {
    type: Boolean,
    default: false,
  },
  maxWidthOrHeight: {
    type: Number,
    default: 800,
  },
  url: {
    type: String,
    default: imgUploadUrl,
  },
})
const imgSrc = defineModel('imgSrc', {required: true})
const emit = defineEmits(['onSuccess', 'onDelete'])
const compressOptions = {
  maxSizeMB: 1,
  maxWidthOrHeight: props.maxWidthOrHeight,
  useWebWorker: true,
}
const fileInputRef = ref(null)
const uploadedFileUrl = ref('')
const isUploading = ref(false)

watchEffect(() => {
  if (imgSrc.value) {
    uploadedFileUrl.value = imageBaseUrl + imgSrc.value
  } else {
    uploadedFileUrl.value = ''
  }
})

const beforeUpload = async (file) => {
  try {
    if (props.needCompression) {
      let blob = await imageCompression(file, compressOptions)
      return new File([blob], file.name, { type: file.type })
    }
    return file
  } catch (error) {
    showFail('图片压缩失败:', error)
    return null
  }
}

const handleFileChange = async (event) => {
  const files = event.target.files
  if (!files || files.length === 0) return

  const file = await beforeUpload(files[0])
  if (!file) return

  isUploading.value = true
  const formData = new FormData()
  formData.append('file', file)

  try {
    const response = await axios.post(props.url, formData, {
      headers: {
        ...headToken,
        'Content-Type': 'multipart/form-data'
      }
    })

    const responseText = typeof response.data === 'string' ? response.data : JSON.stringify(response.data)
    showSuccess('handleFileChange', responseText)
    const resObj = JSON.parse(responseText)
    resObj.src = resObj?.src ?? resObj?.url
    imgSrc.value = resObj.src
    emit('onSuccess', resObj)
  } catch (error) {
    showFail('handleFileChange', error)
  } finally {
    isUploading.value = false
    if (fileInputRef.value) {
      fileInputRef.value.value = ''
    }
  }
}

async function deleteImageByFileName() {
  let path = imgSrc.value
  let res = await apiDeleteImageByPath(path)
  if(res){
    showSuccess(deleteImageByFileName.name, res)
    imgSrc.value = ''
    emit('onDelete')
  }
}

const triggerFileSelect = () => {
  fileInputRef.value?.click()
}

defineExpose({
  triggerUpload: triggerFileSelect
})
</script>

<template>
  <div class="uploader-container">
    <input
      ref="fileInputRef"
      type="file"
      accept="image/*"
      style="display: none"
      @change="handleFileChange"
    />

    <div v-if="uploadedFileUrl" class="image-preview">
      <q-img :src="uploadedFileUrl" fit="cover" />
      <div class="image-actions">
        <q-btn
          color="red"
          icon="delete"
          size="sm"
          @click="deleteImageByFileName"
          :loading="isUploading"
        />
      </div>
    </div>

    <q-btn
      v-else
      color="info"
      label="上传图片"
      size="sm"
      @click="triggerFileSelect"
      :loading="isUploading"
    />
  </div>
</template>

<style scoped>
.uploader-container {
  display: inline-block;
}
.image-preview {
  position: relative;
  display: inline-block;
  width: 100px;
  height: 100px;
}
.image-preview :deep(.q-img__content) {
  background-size: cover;
}
.image-actions {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: rgba(0, 0, 0, 0.5);
  opacity: 0;
  transition: opacity 0.3s;
}
.image-preview:hover .image-actions {
  opacity: 1;
}
</style>