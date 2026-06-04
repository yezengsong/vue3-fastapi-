<script setup lang="js">
import {reactive, ref} from "vue";
import MyHead from "@/components/MyHead.vue";
import {useUserStore} from "@/store/user";
import {storeToRefs} from "pinia";
import {gotoLogin, replaceToShowArticle} from "@/router/my-router";
import PostComponent from "@/components/PostComponent.vue";
import { QCard, QCardSection, QItem, QItemSection, QItemLabel } from 'quasar';

const userStore = useUserStore()
const userRef = storeToRefs(userStore)
const isLogin = ref(userRef.isLogin)
const itemId = ref(0)
const formData = ref({
  title: "",
  description: "",
  price: 0,
  vipPrice: 0,
  content: "",
  src: "",
  id: 0,
})
const imgContents = ref([reactive({
  name: "",
  url: "",
  img_content: "",
  order: 0,
  id: 0,
})]
)
function replaceView(id) {
  replaceToShowArticle(id);

}
</script>

<template>
  <MyHead title="发布文章"></MyHead>
  <q-card v-if="!isLogin" class="login-notice-card">
    <q-card-section>
      <q-item clickable v-ripple @click="gotoLogin(1)">
        <q-item-section>
          <q-item-label>请先登录</q-item-label>
          <q-item-label caption>未登录不能发布文章</q-item-label>
        </q-item-section>
        <q-item-section side>
          <q-icon name="chevron_right" />
        </q-item-section>
      </q-item>
    </q-card-section>
  </q-card>
  <div v-else>
    <PostComponent
        v-model:item-id="itemId"
        v-model:form-data="formData"
        v-model:img-contents="imgContents"
        @onSubmit="(id)=>replaceView(id)">
    </PostComponent>
  </div>
</template>

<style scoped>
.login-notice-card {
  margin: 16px;
}
</style>