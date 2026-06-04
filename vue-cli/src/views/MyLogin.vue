<script setup lang="js">
import {reactive, ref} from "vue";
import {apiGetDetailProfile, apiLogin} from "@/utils/apiUtils";
import {gotoBack, gotoHome, gotoRegister} from "@/router/my-router";
import {storeToRefs} from "pinia";
import {useUserStore} from "@/store/user";
import {useRoute} from "vue-router";
import { QToolbar, QToolbarTitle, QBtn, QIcon, QImg, QForm, QInput, QCard, QCardSection } from 'quasar';

const route = useRoute()
const back = route.params?.back??0
const logoSrc = require("@/assets/logo.png")
const userStore = useUserStore()
const userStoreRef = storeToRefs(userStore)
const formData = reactive({
  username: userStoreRef.userName.value || '',
  password: userStore.getDecodedPwd || '',
})
const isPwd = ref(true)
const isLoading = ref(false)

async function logIn(){
  if (!formData.username || !formData.password) {
    return
  }

  isLoading.value = true
  try {
    let data = await apiLogin(formData)
    if (data) {
      await apiGetDetailProfile()
      console.log('back', back)
      if(back === 1) {
        gotoBack()
      }else {
        gotoHome()
      }
    }
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <!-- 顶部导航栏 -->
    <q-toolbar color="primary" class="shadow-2">
      <q-btn
        flat
        dense
        round
        icon="arrow_back"
        aria-label="Back"
        @click="gotoBack"
      />
      <q-toolbar-title shrink>登录</q-toolbar-title>
    </q-toolbar>

    <!-- 主要内容区域 -->
    <div class="login-content q-pa-md">
      <!-- Logo 区域 -->
      <div class="logo-section q-mb-xl">
        <q-img
          :src="logoSrc"
          class="logo-image rounded-borders shadow-3"
          fit="contain"
          ratio="1"
        />
        <div class="text-h5 text-weight-bold text-center q-mt-md text-primary">
          欢迎回来
        </div>
        <div class="text-subtitle2 text-center text-grey-7 q-mt-xs">
          请登录您的账号以继续
        </div>
      </div>

      <!-- 登录表单卡片 -->
      <q-card class="login-card" flat bordered>
        <q-card-section>
          <q-form @submit.prevent="logIn" class="q-gutter-y-md">
            <!-- 用户名输入框 -->
            <q-input
              v-model="formData.username"
              label="用户名 / 邮箱"
              outlined
              dense
              clearable
              autocomplete="username"
              :rules="[val => !!val || '请输入用户名']"
            >
              <template #prepend>
                <q-icon name="person_outline" color="primary" />
              </template>
            </q-input>

            <!-- 密码输入框 -->
            <q-input
              v-model="formData.password"
              :type="isPwd ? 'password' : 'text'"
              label="密码"
              outlined
              dense
              autocomplete="current-password"
              :rules="[val => !!val || '请输入密码']"
            >
              <template #prepend>
                <q-icon name="lock_outline" color="primary" />
              </template>
              <template #append>
                <q-icon
                  :name="isPwd ? 'visibility_off' : 'visibility'"
                  class="cursor-pointer"
                  color="grey-7"
                  @click="isPwd = !isPwd"
                />
              </template>
            </q-input>

            <!-- 登录按钮 -->
            <q-btn
              label="登 录"
              type="submit"
              color="primary"
              class="full-width q-mt-lg"
              size="lg"
              :loading="isLoading"
              unelevated
              rounded
            />
          </q-form>
        </q-card-section>
      </q-card>

      <!-- 注册链接 -->
      <div class="register-section q-mt-lg text-center">
        <span class="text-grey-7">还没有账号？</span>
        <q-btn
          flat
          color="primary"
          label="立即注册"
          @click="gotoRegister"
          no-caps
          class="q-ml-sm"
        />
      </div>
    </div>
  </div>
</template>

<style scoped>
.login-page {
  min-height: 100vh;
  background: white;
  display: flex;
  flex-direction: column;
}

.login-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  max-width: 500px;
  margin: 0 auto;
  width: 100%;
}

.logo-section {
  text-align: center;
}

.logo-image {
  width: 120px;
  height: 120px;
  margin: 0 auto;
  background-color: white;
  padding: 10px;
}

.login-card {
  background-color: white;
  border-radius: 12px;
  overflow: hidden;
}

.register-section {
  padding: 10px 0;
}

.full-width {
  width: 100%;
}

.cursor-pointer {
  cursor: pointer;
}

/* 响应式调整 */
@media (max-width: 600px) {
  .login-content {
    padding: 20px 16px;
  }

  .logo-image {
    width: 100px;
    height: 100px;
  }
}
</style>