<script setup lang="js">
import { IconMessage, IconDelete, IconPlus } from "@arco-design/web-vue/es/icon";
import { useCounterStore } from "@/store/counter-store";
import { storeToRefs } from "pinia";
import MyHead from "@/components/MyHead.vue";
import ErrorState from "@/components/ErrorState.vue"
import {imageBaseUrl} from "@/store/basic-data";
import {formatDateTime} from "@/utils/formatUtils";
import {useUserStore} from "@/store/user";
import MyCard from "@/components/MyCard.vue";
import CustomDialog from '@/components/CustomDialog.vue';
import {gotoLogin} from "@/router/my-router";
import {computed, onMounted, reactive, ref} from "vue";
import {
  apiDeleteCommentById,
  apiGetCommentsByItemId,
  apiGetItemById,
  apiPostComment,
  apiPostReply,
  apiDeleteReplyById,
  apiUploadCommentImage,
  apiUploadReplyImage,
} from "@/utils/apiUtils";
import imageCompression from "browser-image-compression";
import {showFail} from "@/utils/showMessages";

const showDialog = ref(false)
const dialogTitle = ref('')
const dialogMessage = ref('')
const currentItemToDelete = ref(null)
const deleteType = ref('comment') // 'comment' 或 'reply'

const showPop = ref(false)
const useCounter = useCounterStore()
const userState = useUserStore()
const { commentCounter } = storeToRefs(useCounter)
const isLogin = storeToRefs(userState)
const uuid = userState.uuid
const props = defineProps({
  id: String
})

// ========== 一级评论数据 ==========
const commentData = reactive({
  content: "",
  hint: "",
  order: 0,
})

// ========== 二级评论（回复）数据 ==========
const replyData = reactive({
  content: "",
  parent_comment_id: null, // 父评论ID
  replying_to: null, // 正在回复的评论对象
})

const userAvatar = imageBaseUrl+userState.avatar

const { comments, error, isLoading } = apiGetCommentsByItemId(commentCounter, props.id)
const itemRefreshCount = ref(0)
const isNoComment = computed(() => {
  return comments==null||comments.value==null||comments.value.length===0
})
const {itemData}=apiGetItemById(props.id, itemRefreshCount)
const computedTitle=computed(()=>{
  return itemData.value?.title??""
})

function changePopStatus() {
  showPop.value = !showPop.value
  if(showPop.value){
    itemRefreshCount.value++
  }
}
function refreshFun(){
  useCounter.incrementCommentCounter()
}

// ========== 图片压缩配置 ==========
const compressOptions = {
  maxSizeMB: 1,
  maxWidthOrHeight: 800,
  useWebWorker: true,
}

// ========== 一级评论图片上传状态 ==========
const commentImages = ref([]) // 待上传的图片文件列表
const commentUploading = ref(false)

// ========== 二级评论（回复）图片上传状态 ==========
const replyImages = ref([]) // 待上传的回复图片文件列表
const replyUploading = ref(false)

// ========== 设置回复（二级评论）==========
function setReply(comment) {
  replyData.parent_comment_id = comment.id
  replyData.replying_to = comment
  replyData.content = ''
  replyImages.value = []
}

// ========== 取消回复 ==========
function cancelReply() {
  replyData.parent_comment_id = null
  replyData.replying_to = null
  replyData.content = ''
  replyImages.value = []
}

// ========== 取消评论提示 ==========
function cancelCommentHint() {
  commentData.hint = ''
}

// ========== 图片压缩处理 ==========
async function compressImage(file) {
  try {
    const compressedFile = await imageCompression(file, compressOptions)
    return compressedFile
  } catch (error) {
    console.error('图片压缩失败:', error)
    return file
  }
}

// ========== 处理评论图片选择 ==========
async function handleCommentImageSelect(event) {
  const files = event.target.files
  if (!files || files.length === 0) return

  const file = await compressImage(files[0])
  commentImages.value.push({
    file: file,
    preview: URL.createObjectURL(file),
    uploaded: false
  })

  event.target.value = ''
}

// ========== 删除待上传的评论图片 ==========
function removeCommentImage(index) {
  URL.revokeObjectURL(commentImages.value[index].preview)
  commentImages.value.splice(index, 1)
}

// ========== 处理回复图片选择 ==========
async function handleReplyImageSelect(event) {
  const files = event.target.files
  if (!files || files.length === 0) return

  const file = await compressImage(files[0])
  replyImages.value.push({
    file: file,
    preview: URL.createObjectURL(file),
    uploaded: false
  })

  event.target.value = ''
}

// ========== 删除待上传的回复图片 ==========
function removeReplyImage(index) {
  URL.revokeObjectURL(replyImages.value[index].preview)
  replyImages.value.splice(index, 1)
}

// ========== 发送一级评论 ==========
async function addComment() {
  // 检查是否有内容或图片，至少需要其中一个
  if (!commentData.content.trim() && commentImages.value.length === 0) {
    showFail('请输入评论内容或添加图片')
    return
  }

  commentUploading.value = true
  try {
    const result = await apiPostComment(props.id, commentData)

    let newCommentId = null

    if (result && Array.isArray(result) && result.length > 0) {
      newCommentId = result[0].id
    } else if (result && result.id) {
      newCommentId = result.id
    } else {
      console.error('无法获取评论ID，result:', result)
    }

    if (newCommentId && commentImages.value.length > 0) {
      for (let i = 0; i < commentImages.value.length; i++) {
        const img = commentImages.value[i]
        if (!img.uploaded) {
          try {
            await apiUploadCommentImage(newCommentId, img.file)
            img.uploaded = true
          } catch (uploadError) {
            console.error(`图片 ${i + 1} 上传失败:`, uploadError)
            showFail('图片上传失败', '请重试')
          }
        }
      }

      await new Promise(resolve => setTimeout(resolve, 500))
    } else if (commentImages.value.length > 0) {
      console.warn('未能获取新评论ID，跳过图片上传')
    }

    commentData.hint = ''
    commentData.content = ''
    commentImages.value.forEach(img => URL.revokeObjectURL(img.preview))
    commentImages.value = []

    refreshFun()
  } catch (error) {
    console.error('发表评论失败:', error)
  } finally {
    commentUploading.value = false
  }
}

// ========== 发送二级评论（回复）==========
async function addReply() {
  if (!replyData.parent_comment_id) {
    return
  }

  // 检查是否有内容或图片，至少需要其中一个
  if (!replyData.content.trim() && replyImages.value.length === 0) {
    showFail('请输入评论内容或添加图片')
    return
  }

  replyUploading.value = true
  try {
    const params = {
      content: replyData.content || '', // 允许空内容
      order: 0,
      hint: '回复 @' + replyData.replying_to.owner.name
    }

    const result = await apiPostReply(replyData.parent_comment_id, params)

    let newReplyId = null

    if (result && Array.isArray(result) && result.length > 0) {
      newReplyId = result[0].id
    } else if (result && result.id) {
      newReplyId = result.id
    } else {
      console.error('无法获取回复ID，result:', result)
    }

    if (newReplyId && replyImages.value.length > 0) {
      for (let i = 0; i < replyImages.value.length; i++) {
        const img = replyImages.value[i]
        if (!img.uploaded) {
          try {
            await apiUploadReplyImage(newReplyId, img.file)
            img.uploaded = true
          } catch (uploadError) {
            console.error(`图片 ${i + 1} 上传失败:`, uploadError)
            showFail('回复图片上传失败', '请重试')
          }
        }
      }
    } else if (replyImages.value.length > 0) {
      console.warn('未能获取新回复ID，跳过图片上传')
    }

    cancelReply()

    refreshFun()
  } catch (error) {
    console.error('发表回复失败:', error)
  } finally {
    replyUploading.value = false
  }
}

// ========== 删除一级评论 ==========
async function deleteComment(item) {
  await apiDeleteCommentById(item.id)
  refreshFun()
}

// ========== 删除二级评论（回复）==========
async function deleteReply(reply) {
  await apiDeleteReplyById(reply.id)
  refreshFun()
}

// ========== 确认删除一级评论 ==========
function commitDeleteComment(item) {
  currentItemToDelete.value = item
  deleteType.value = 'comment'
  dialogTitle.value = '确认删除评论'
  const replyCount = item.replies ? item.replies.length : 0
  dialogMessage.value = `确定要删除这条评论吗？${replyCount > 0 ? `

注意：这将同时删除该评论下的 ${replyCount} 条回复。` : ''}

${item.content}`
  showDialog.value = true
}

// ========== 确认删除二级评论（回复）==========
function commitDeleteReply(reply) {
  currentItemToDelete.value = reply
  deleteType.value = 'reply'
  dialogTitle.value = '确认删除回复'
  dialogMessage.value = `确定要删除这条回复吗？\n\n${reply.content}`
  showDialog.value = true
}

// ========== 处理确认删除 ==========
function handleConfirmDelete() {
  if(currentItemToDelete.value) {
    if (deleteType.value === 'comment') {
      deleteComment(currentItemToDelete.value)
    } else {
      deleteReply(currentItemToDelete.value)
    }
  }
}

onMounted(async  () => {
  refreshFun()
  itemRefreshCount.value ++
})
</script>

<template>
  <div class="comment-page">
    <CustomDialog
      v-model="showDialog"
      :title="dialogTitle"
      :message="dialogMessage"
      confirm-text="删除"
      cancel-text="取消"
      confirm-color="negative"
      @confirm="handleConfirmDelete"
    />

    <div class="header-area">
      <MyHead :title="computedTitle" @click="changePopStatus"></MyHead>
    </div>

    <div class="scroll-area">
      <div v-if="showPop" class="card-wrapper">
        <MyCard v-bind="itemData"></MyCard>
      </div>

      <div v-if="error">
        <ErrorState :error="error"
                    :isLoading="isLoading"
                    @refreshFun="refreshFun">
        </ErrorState>
      </div>

      <div v-if="isNoComment" class="empty-wrapper">
        <div class="text-center">
          <q-icon name="inbox" size="64px" color="grey-5" />
          <div class="q-mt-md text-subtitle1 text-grey-7">无评论信息</div>
        </div>
      </div>

      <!-- ========== 遍历一级评论列表 ========== -->
      <div v-for="(item) in comments" :key="item.id" class="comment-item">
        <a-comment align="right"
                   :author="item.owner.name"
                   :avatar="imageBaseUrl+item.owner.avatar"
                   :datetime="formatDateTime(item.create_time)">
          <template #actions>
            <!-- ========== 回复按钮（生成二级评论）========== -->
            <span @click="setReply(item)">
              <IconMessage></IconMessage>回复
            </span>
            <span v-if="item.owner_id === uuid"
                  @click="commitDeleteComment(item)">
              <IconDelete></IconDelete>删除
            </span>
          </template>
          <template #content>
            <div v-if="item.hint" class="comment-hint">
              {{ item.hint }}
            </div>
            <div class="comment-content">
              {{ item.content }}
            </div>

            <!-- ========== 显示一级评论的图片列表 ========== -->
            <div v-if="item.images && item.images.length > 0" class="comment-images">
              <img v-for="(img, idx) in item.images"
                   :key="idx"
                   :src="imageBaseUrl + img.url"
                   class="comment-image"
                   alt="评论图片" />
            </div>
          </template>
        </a-comment>

        <!-- ========== 如果正在回复该评论，显示回复输入框 ========== -->
        <div v-if="replyData.parent_comment_id === item.id" class="reply-input-container">
          <a-comment align="right" :avatar="userAvatar">
            <template #actions>
              <q-btn size="sm" color="grey-7" flat @click="cancelReply">取消</q-btn>
              <q-btn size="sm" color="primary" @click="addReply" :loading="replyUploading">发送回复</q-btn>
            </template>
            <template #content>
              <div class="reply-hint">
                回复 @{{ replyData.replying_to.owner.name }}
              </div>
              <a-input
                placeholder="写下你的回复..."
                v-model="replyData.content"
                @keyup.enter="addReply"
              />

              <!-- ========== 回复图片预览区域 ========== -->
              <div v-if="replyImages.length > 0" class="image-preview-list">
                <div v-for="(img, idx) in replyImages" :key="idx" class="preview-item">
                  <img :src="img.preview" class="preview-image" alt="预览" />
                  <button class="remove-btn" @click="removeReplyImage(idx)">×</button>
                </div>
              </div>

              <!-- ========== 回复图片上传按钮 ========== -->
              <div class="image-upload-area">
                <input
                  type="file"
                  accept="image/*"
                  style="display: none"
                  :id="'reply-image-input-' + item.id"
                  @change="handleReplyImageSelect"
                />
                <label :for="'reply-image-input-' + item.id" class="upload-btn">
                  <IconPlus /> 添加图片
                </label>
              </div>
            </template>
          </a-comment>
        </div>

        <!-- ========== 显示二级评论（回复）列表 ========== -->
        <div v-if="item.replies && item.replies.length > 0" class="replies-container">
          <div v-for="(reply) in item.replies" :key="reply.id" class="reply-item">
            <a-comment align="right"
                       :author="reply.owner.name"
                       :avatar="imageBaseUrl+reply.owner.avatar"
                       :datetime="formatDateTime(reply.create_time)"
                       class="reply-comment">
              <template #actions>
                <!-- ========== 二级评论也可以被回复 ========== -->
                <span v-if="reply.owner_id === uuid"
                      @click="commitDeleteReply(reply)">
                  <IconDelete></IconDelete>删除
                </span>
              </template>
              <template #content>
                <div v-if="reply.hint" class="comment-hint">
                  {{ reply.hint }}
                </div>
                <div class="comment-content">
                  {{ reply.content }}
                </div>

                <!-- ========== 显示回复的图片列表 ========== -->
                <div v-if="reply.images && reply.images.length > 0" class="comment-images">
                  <img v-for="(img, idx) in reply.images"
                       :key="idx"
                       :src="imageBaseUrl + img.url"
                       class="comment-image"
                       alt="回复图片" />
                </div>
              </template>
            </a-comment>
          </div>
        </div>
      </div>
    </div>

    <!-- ========== 底部一级评论输入区域 ========== -->
    <div class="bottom-input-area">
      <a-comment align="right" v-if="isLogin" :avatar="userAvatar">
        <template #actions>
          <q-btn size="sm" color="primary" outline
                 v-if="!useCounter.commentCounterEnabled"
                 :loading="isLoading"
                 @click="refreshFun">刷新</q-btn>
          <q-btn size="sm" color="primary" @click="addComment" :loading="commentUploading">发送评论</q-btn>
        </template>
        <template #content>
          <!-- 显示引用提示 -->
          <div v-if="commentData.hint" class="comment-hint-container">
            <q-input v-model="commentData.hint" readonly dense outlined>
              <template #append>
                <q-btn flat dense icon="close" @click="cancelCommentHint" color="grey-7" />
              </template>
            </q-input>
          </div>
          <a-input
            placeholder="写下你的评论..."
            v-model="commentData.content"
            @keyup.enter="addComment"
          />

          <!-- ========== 评论图片预览区域 ========== -->
          <div v-if="commentImages.length > 0" class="image-preview-list">
            <div v-for="(img, idx) in commentImages" :key="idx" class="preview-item">
              <img :src="img.preview" class="preview-image" alt="预览" />
              <button class="remove-btn" @click="removeCommentImage(idx)">×</button>
            </div>
          </div>

          <!-- ========== 评论图片上传按钮 ========== -->
          <div class="image-upload-area">
            <input
              type="file"
              accept="image/*"
              style="display: none"
              id="comment-image-input"
              @change="handleCommentImageSelect"
            />
            <label for="comment-image-input" class="upload-btn">
              <IconPlus /> 添加图片
            </label>
          </div>
        </template>
      </a-comment>
      <q-list v-else>
        <q-item clickable v-ripple @click="gotoLogin(1)">
          <q-item-section>
            <q-item-label>未登录，不能评论</q-item-label>
          </q-item-section>
          <q-item-section side>
            <q-icon name="chevron_right" />
          </q-item-section>
        </q-item>
      </q-list>
    </div>
  </div>
</template>

<style scoped>
.comment-page {
  height: 100vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background-color: var(--color-bg-1);
}
.header-area {
  flex-shrink: 0;
}

.scroll-area {
  flex: 1;
  overflow-y: auto;
  padding: 16px 5% 0 5%;
}
.card-wrapper {
  margin-bottom: 16px;
}
.empty-wrapper {
  padding: 32px 0;
  text-align: center;
}

.bottom-input-area {
  flex-shrink: 0;
  border-top: 1px solid var(--color-border-2);
  background-color: var(--color-bg-2);
  padding: 12px 5% 12px 5%;
  padding-bottom: max(12px, env(safe-area-inset-bottom));
}

.actions {
  display: inline-block;
  padding: 0 4px;
  color: var(--color-text-1);
  line-height: 24px;
  background: transparent;
  border-radius: 2px;
  cursor: pointer;
  transition: all 0.1s ease;
}
.actions:hover {
  background: var(--color-fill-3);
}

/* ========== 评论项样式 ========== */
.comment-item {
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f0f0f0;
}

.comment-hint {
  color: #999;
  font-size: 13px;
  margin-bottom: 6px;
  padding: 6px 10px;
  background-color: #f5f5f5;
  border-radius: 4px;
}

.comment-content {
  font-size: 14px;
  line-height: 1.6;
  color: #333;
}

/* ========== 评论图片样式 ========== */
.comment-images {
  display: flex;
  gap: 8px;
  margin-top: 10px;
  flex-wrap: wrap;
}

.comment-image {
  width: 80px;
  height: 80px;
  object-fit: cover;
  border-radius: 6px;
  cursor: pointer;
  transition: transform 0.2s;
}

.comment-image:hover {
  transform: scale(1.05);
}

/* ========== 回复输入框容器 ========== */
.reply-input-container {
  margin-left: 48px;
  margin-top: 12px;
  margin-bottom: 12px;
  padding: 12px;
  background-color: #f9f9f9;
  border-radius: 8px;
  border-left: 3px solid #1976d2;
}

.reply-hint {
  font-size: 13px;
  color: #1976d2;
  margin-bottom: 8px;
  font-weight: 500;
}

/* ========== 回复容器样式（缩进显示）========== */
.replies-container {
  margin-left: 48px;
  margin-top: 12px;
  padding: 12px 16px;
  background-color: #fafafa;
  border-radius: 8px;
  border-left: 3px solid #e0e0e0;
}

.reply-item {
  margin-bottom: 12px;
}

.reply-item:last-child {
  margin-bottom: 0;
}

.reply-comment {
  padding: 8px 0;
}

/* ========== 引用提示容器样式 ========== */
.comment-hint-container {
  margin-bottom: 8px;
}

/* ========== 图片预览区域样式 ========== */
.image-preview-list {
  display: flex;
  gap: 8px;
  margin-top: 10px;
  flex-wrap: wrap;
}

.preview-item {
  position: relative;
  width: 80px;
  height: 80px;
}

.preview-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 6px;
  border: 1px solid #e0e0e0;
}

.remove-btn {
  position: absolute;
  top: -6px;
  right: -6px;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background-color: #ff4d4f;
  color: white;
  border: 2px solid white;
  font-size: 16px;
  line-height: 1;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
  transition: transform 0.2s;
}

.remove-btn:hover {
  transform: scale(1.1);
  background-color: #ff7875;
}

/* ========== 图片上传按钮样式 ========== */
.image-upload-area {
  margin-top: 10px;
}

.upload-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 6px 12px;
  background-color: #f0f0f0;
  border: 1px dashed #d9d9d9;
  border-radius: 6px;
  cursor: pointer;
  font-size: 13px;
  color: #666;
  transition: all 0.2s;
}

.upload-btn:hover {
  background-color: #e6f7ff;
  border-color: #1890ff;
  color: #1890ff;
}

.upload-btn svg {
  font-size: 16px;
}
</style>