<script setup lang="js">
import { reactive, ref } from "vue";
import { apiRegister } from "@/utils/apiUtils";
import { gotoBack, gotoHome } from "@/router/my-router";
import { alterFail } from "@/utils/showMessages";
import { QToolbar, QToolbarTitle, QBtn, QForm, QInput } from 'quasar';

const formData = reactive({
  email: "",
  password: "",
  password2: "",
})
const formRef = ref(null)

const emailRule = val => (val && val.length > 0) || '请输入邮箱'
const passwordRule = val => (val && val.length >= 6) || '密码至少6位'
const password2Rule = val => (val === formData.password) || '两次密码不一致'

async function register() {
  try {
    const valid = await formRef.value?.validate()
    console.log('验证结果:', valid)

    if(valid === true) {
      let registerData = {
        email: formData.email,
        password: formData.password
      }
      let data = await apiRegister(registerData)
      if (data) {
        gotoHome()
      }
    } else {
      alterFail(register.name, '请填写完整的表单信息')
    }
  } catch (err) {
    console.error('验证异常:', err)
    alterFail(register.name, '表单验证出错')
  }
}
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

  <div class="register-container">
    <div class="icon-area">
      <q-icon name="person_add" size="100%" color="darkblue" />
    </div>

    <q-form
      ref="formRef"
      :model="formData"
      class="q-gutter-y-md register-form"
    >
      <q-input
        v-model="formData.email"
        label="Email"
        placeholder="输入 Email"
        outlined
        clearable
        type="text"
        :rules="[emailRule]"
      >
        <template #prepend>
          <q-icon name="email" />
        </template>
      </q-input>

      <q-input
        v-model="formData.password"
        label="密码"
        placeholder="输入密码"
        outlined
        clearable
        type="password"
        :rules="[passwordRule]"
      >
        <template #prepend>
          <q-icon name="lock" />
        </template>
      </q-input>

      <q-input
        v-model="formData.password2"
        label="确认密码"
        placeholder="再次输入密码"
        outlined
        clearable
        type="password"
        :rules="[password2Rule]"
      >
        <template #prepend>
          <q-icon name="lock" />
        </template>
      </q-input>
    </q-form>

    <div class="center q-mt-lg">
      <q-btn
        color="info"
        label="注册"
        @click="register"
      />
    </div>
  </div>
</template>

<style scoped>
.my-navbar {
  position: sticky;
  top: 0;
  z-index: 1000;
}
.register-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 24px;
}
.icon-area {
  width: 100%;
  max-width: 200px;
  height: 40vh;
  margin-bottom: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.register-form {
  width: 100%;
  max-width: 400px;
}
.center {
  display: flex;
  justify-content: center;
}
</style>