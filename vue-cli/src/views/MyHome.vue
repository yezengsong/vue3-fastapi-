<script setup lang="js">
import {computed, h, onMounted, shallowRef} from "vue";
import { IconApps, IconHome, IconMessage, IconUser } from '@arco-design/web-vue/es/icon';
import { loginOnLaunch } from "@/utils/apiUtils";
import { gotoLogin } from "@/router/my-router";
import AllArticles from '@/views/AllArticles'
import MyArticles from '@/views/MyArticles'
import MyComments from '@/views/MyComments'
import MyProfile from '@/views/MyProfile'
import {useUserStore} from "@/store/user";

const userStore = useUserStore()

const components = [
    AllArticles,
    MyArticles,
    MyComments,
    MyProfile,
]

const activeTab = computed({
  get: () => userStore.activeTab,
  set: (val) => userStore.setActiveTab(val)
})

const currentComponent = shallowRef(components[activeTab.value])
const List = [
  {
    title: '所有文章',
    icon: h(IconApps),
    name: 'find'
  },
  {
    title: '我的文章',
    icon: h(IconHome),
    name: 'home'
  },
  {
    title: '我的评论',
    icon: h(IconMessage),
    name: 'comment'
  },
  {
    title: '叶增松',
    icon: h(IconUser),
    name: 'my'
  },
]
onMounted(() => {
  loginOnLaunch().catch(e => {
    console.log('loginOnLaunch', e)
    gotoLogin();
  })
  currentComponent.value = components[activeTab.value]
})
onMounted(() => {
  tabSwitch(null, activeTab.value)
})
const tabSwitch = (_, index) => {
  console.log(index)
  currentComponent.value = components[index]
  activeTab.value = index
}
</script>

<template>
  <keep-alive>
    <component :is="currentComponent"></component>
  </keep-alive>
  <div class="bottom-tabbar">
    <a-row class="tabbar-row">
      <a-col
        v-for="item in List"
        :key="item.name"
        class="tabbar-item"
        @click="tabSwitch(null, List.indexOf(item))"
      >
        <div :class="['tabbar-icon', activeTab === List.indexOf(item) ? 'active' : '']">
          <component :is="item.icon" />
        </div>
        <div :class="['tabbar-title', activeTab === List.indexOf(item) ? 'active' : '']">
          {{ item.title }}
        </div>
      </a-col>
    </a-row>
  </div>
</template>

<style scoped>
.bottom-tabbar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: white;
  border-top: 1px solid #e8e8e8;
  z-index: 1000;
}
.tabbar-row {
  display: flex;
  justify-content: space-around;
}
.tabbar-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px 0;
  cursor: pointer;
}
.tabbar-icon {
  font-size: 24px;
  color: #505050;
  margin-bottom: 4px;
}
.tabbar-icon.active {
  color: #1976D2;
}
.tabbar-title {
  font-size: 12px;
  color: #505050;
}
.tabbar-title.active {
  color: #1976D2;
}
</style>