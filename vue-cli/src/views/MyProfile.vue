<script setup lang="js">
import { storeToRefs } from "pinia";
import { useUserStore } from "@/store/user";
import {onActivated, onMounted, reactive, ref} from "vue";
import { apiGetDetailProfile, apiLogout, apiModifyPassword, apiRenameMe } from "@/utils/apiUtils";
import {gotoLogin as login, gotoBack, gotoSettings} from "@/router/my-router";
import { imageBaseUrl } from "@/store/basic-data";
import {
  QAvatar,
  QInput,
  QBtn,
  QList,
  QItem,
  QItemSection,
  QItemLabel,
  QIcon,
  QToolbar,
  QToolbarTitle,
  QSpinnerDots,
  QSlideTransition,
} from 'quasar';
import ImageUploader from "@/components/ImageUploader.vue";
import CustomDialog from '@/components/CustomDialog.vue';

const userStore = useUserStore()
const userStoreRef = storeToRefs(userStore)
const userDetail = reactive({
  name: "",
  avatar: "",
  id: 0,
  uuid: "",
  items: [],
  comments: [],
  email: ""
})
const renameData = reactive({
  name: "",
  avatar: ""
})
const nameView = ref(false)
const showUploader = ref(false)
const showDialog = ref(false)
const pwdView = ref(false)
const newPwd = ref(userStore.getDecodedPwd)
const inputTypes = ['password', 'text']
const pwdStyle = ref(inputTypes[0])
const isLoading = ref(false)
const imageUploaderRef = ref(null)
const isAvatarExpanded = ref(false)

async function modifyProfile(){
  await apiRenameMe(renameData)
  await getProfileDetail()
  showUploader.value = false
}
async function changePassWord(){
  let data = await apiModifyPassword(newPwd.value)
  if (data) {
    userStore.setPassword(newPwd.value)
  }
}
function changePwdStyle() {
  if (pwdStyle.value === inputTypes[0]) {
    pwdStyle.value = inputTypes[1]
  } else {
    pwdStyle.value = inputTypes[0]
  }
}
const isNameExpanded = ref(false)
const isPwdExpanded = ref(false)

function toggleAvatarView() {
  isAvatarExpanded.value = !isAvatarExpanded.value
}

function toggleNameView() {
  isNameExpanded.value = !isNameExpanded.value
  nameView.value = isNameExpanded.value
}

function togglePwdView() {
  isPwdExpanded.value = !isPwdExpanded.value
  pwdView.value = isPwdExpanded.value
  if (pwdView.value) {
    newPwd.value = userStore.getDecodedPwd
  }
}

function showUploadConfirm() {
  showDialog.value = true
}
function handleConfirmUpload() {
  // 先删除现有头像
  renameData.avatar = ''
  // 关闭对话框
  showDialog.value = false
  // 延迟触发文件选择，确保 DOM 已更新
  setTimeout(() => {
    if (imageUploaderRef.value) {
      imageUploaderRef.value.triggerUpload()
    }
  }, 100)
}
async function logout(){
  await apiLogout()
}
function gotoLogin(){
  login()
}
async function getProfileDetail() {
  if (!userStore.isLogin) {
    console.log('User not logged in, skipping profile fetch')
    return
  }

  isLoading.value = true
  try {
    let data = await apiGetDetailProfile()
    if(data){
      Object.assign(userDetail, data)
      userDetail.avatar = imageBaseUrl + data.avatar
      renameData.name = userDetail.name
      renameData.avatar = data.avatar
    }
  } catch (error) {
    console.error('Failed to get profile detail:', error)
    // 如果是 401 错误，清除登录状态
    if (error.message === 'Unauthorized') {
      userStore.setLoginState(false)
      userStore.setToken("")
      userStore.setUser({})
      userStore.setUserDetail({})
    }
  } finally {
    isLoading.value = false
  }
}
function gotoMyArticles() {

}
function  gotoMyComments() {

}
onMounted(async ()=>{
  if(userStore.isLogin){
    getProfileDetail();
  }
})
onActivated(() => {
  if(userStore.isLogin){
    getProfileDetail()
  }
})
</script>

<template>
  <div class="my-navbar">
    <q-toolbar color="primary">
      <q-btn
        flat
        dense
        round
        icon="arrow_back"
        aria-label="Back"
        @click="gotoBack"
      />
      <q-toolbar-title>23211860101 叶增松</q-toolbar-title>
    </q-toolbar>
  </div>

  <!-- 确认对话框 -->
  <CustomDialog
    v-model="showDialog"
    title="更换头像"
    message="确定要更换头像吗？当前头像将被删除。"
    confirm-text="确定"
    cancel-text="取消"
    confirm-color="negative"
    @confirm="handleConfirmUpload"
  />

  <!-- 已登录状态 -->
  <div v-if="userStoreRef.isLogin.value && !isLoading" class="profile-content">
    <!-- 头像设置项（可展开，带头像预览） -->
    <q-list separator>
      <q-item clickable v-ripple @click="toggleAvatarView">
        <q-item-section avatar>
          <q-avatar size="40px">
            <img :src="userDetail.avatar" alt="avatar">
          </q-avatar>
        </q-item-section>

        <q-item-section>
          <q-item-label>头像</q-item-label>
        </q-item-section>

        <q-item-section side>
          <q-icon
            name="chevron_right"
            :class="{ 'rotated': isAvatarExpanded }"
            class="expand-icon"
          />
        </q-item-section>
      </q-item>
    </q-list>

    <q-slide-transition>
      <div v-if="isAvatarExpanded">
        <q-card>
          <q-card-section class="avatar-upload-content">
            <!-- 当前头像预览和更换按钮横排 -->
            <div class="avatar-row">
              <div class="current-avatar">
                <q-avatar size="80px">
                  <img :src="userDetail.avatar" alt="avatar">
                </q-avatar>
              </div>

              <!-- 更换头像按钮 -->
              <q-btn
                v-if="!showUploader"
                color="primary"
                label="上传头像"
                icon="photo_camera"
                unelevated
                @click="showUploadConfirm"
              />
            </div>

            <!-- 上传组件（隐藏但保持渲染） -->
            <div v-show="showUploader" class="uploader-wrapper" style="display: none;">
              <ImageUploader
                ref="imageUploaderRef"
                v-model:img-src="renameData.avatar"
                need-compression
                @onSuccess="modifyProfile"
              />
            </div>
          </q-card-section>
        </q-card>
      </div>
    </q-slide-transition>

    <q-list separator>
      <q-item>
        <q-item-section>
          <q-item-label caption>UUID</q-item-label>
          <q-item-label>{{ userDetail.uuid }}</q-item-label>
        </q-item-section>
      </q-item>

      <q-item clickable v-ripple @click="toggleNameView">
        <q-item-section>
          <q-item-label>姓名</q-item-label>
        </q-item-section>
        <q-item-section side>
          <q-item-label caption>{{ userDetail.name }}</q-item-label>
        </q-item-section>
        <q-item-section side>
          <q-icon
            name="chevron_right"
            :class="{ 'rotated': isNameExpanded }"
            class="expand-icon"
          />
        </q-item-section>
      </q-item>
    </q-list>

    <q-slide-transition>
      <div v-if="nameView">
        <q-input
          v-model="renameData.name"
          label="请输入姓名"
          outlined
          clearable
          class="q-ma-md"
        >
          <template #append>
            <q-btn
              color="info"
              label="确定"
              size="sm"
              @click="modifyProfile"
            />
          </template>
        </q-input>
      </div>
    </q-slide-transition>

    <q-list separator>
      <q-item>
        <q-item-section>
          <q-item-label>Email</q-item-label>
        </q-item-section>
        <q-item-section side>
          <q-item-label caption>{{ userDetail.email }}</q-item-label>
        </q-item-section>
      </q-item>

      <q-item clickable v-ripple @click="togglePwdView">
        <q-item-section>
          <q-item-label>修改密码</q-item-label>
        </q-item-section>
        <q-item-section side>
          <q-icon
            name="chevron_right"
            :class="{ 'rotated': isPwdExpanded }"
            class="expand-icon"
          />
        </q-item-section>
      </q-item>
    </q-list>

    <q-slide-transition>
      <div v-if="pwdView">
        <q-input
          v-model="newPwd"
          label="请输入新密码"
          :type="pwdStyle"
          outlined
          clearable
          class="q-ma-md"
        >
          <template #prepend>
            <q-icon
              :name="pwdStyle === 'password' ? 'visibility_off' : 'visibility'"
              @click="changePwdStyle"
              style="cursor: pointer;"
            />
          </template>
          <template #append>
            <q-btn
              color="info"
              label="确定"
              size="sm"
              @click="changePassWord"
            />
          </template>
        </q-input>
      </div>
    </q-slide-transition>

    <q-list separator>
      <q-item clickable v-ripple @click="gotoMyArticles">
        <q-item-section>
          <q-item-label>发表文章数</q-item-label>
        </q-item-section>
        <q-item-section side>
          <q-item-label caption>{{ userDetail.items.length }}</q-item-label>
        </q-item-section>
        <q-item-section side>
          <q-icon name="chevron_right" />
        </q-item-section>
      </q-item>

      <q-item clickable v-ripple @click="gotoMyComments">
        <q-item-section>
          <q-item-label>发表评论数</q-item-label>
        </q-item-section>
        <q-item-section side>
          <q-item-label caption>{{ userDetail.comments.length }}</q-item-label>
        </q-item-section>
        <q-item-section side>
          <q-icon name="chevron_right" />
        </q-item-section>
      </q-item>

      <q-item clickable v-ripple @click="gotoSettings">
        <q-item-section>
          <q-item-label>参数设置</q-item-label>
        </q-item-section>
        <q-item-section side>
          <q-icon name="chevron_right" />
        </q-item-section>
      </q-item>
    </q-list>

    <div class="center q-mt-lg">
      <q-btn
        color="primary"
        label="登出"
        @click="logout"
      />
    </div>
  </div>

  <!-- 加载中状态 -->
  <div v-else-if="isLoading" class="center loading-state">
    <q-spinner-dots color="primary" size="50px" />
    <div class="q-mt-md text-subtitle1 text-grey-7">加载中...</div>
  </div>

  <!-- 未登录状态 -->
  <div v-else class="center unlogged-state">
    <q-icon name="account_circle" size="80px" color="grey-5" />
    <div class="q-mt-md text-h6 text-grey-7">请先登录</div>
    <div class="q-mt-sm text-subtitle2 text-grey-6">登录后可以查看和编辑个人资料</div>
    <q-btn
      color="primary"
      label="去登录"
      icon="login"
      class="q-mt-lg"
      size="lg"
      unelevated
      @click="gotoLogin"
    />
  </div>
</template>

<style scoped>
.my-navbar {
  position: sticky;
  top: 0;
  z-index: 1000;
}
.profile-content {
  /* 添加底部内边距，避免被底部导航栏遮挡 */
  padding-bottom: 80px;
}

/* 自定义 q-expansion-item 箭头初始方向为向右 */
.avatar-upload-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  padding: 20px;
}

/* 移除 q-card 的阴影效果 */
:deep(.q-card) {
  box-shadow: none !important;
}

.avatar-row {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: left;
  gap: 24px;
  width: 100%;
}

.current-avatar {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.expand-icon {
  transition: transform 0.3s ease;
  transform: rotate(0deg);
}

.expand-icon.rotated {
  transform: rotate(90deg);
}

.uploader-wrapper {
  width: 100%;
}

.center{
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  margin-top: 10px;
  padding: 40px 20px;
}
.loading-state {
  min-height: 50vh;
}
.unlogged-state {
  min-height: 60vh;
}
span {
  color: black;
  margin-right: 15px;
}
</style>