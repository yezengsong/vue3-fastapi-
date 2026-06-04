<script setup lang="js">
import { useCounterStore } from "@/store/counter-store";
import { onMounted, onUnmounted } from "vue";
import { RouterView } from "vue-router";

const counterStore = useCounterStore()

onMounted(() => {
  counterStore.startTimer()
})
onUnmounted(() => {
  counterStore.stopTimer()
})
</script>

<template>
  <div>
    <RouterView v-slot="{Component}">
      <KeepAlive include="MyHome, ShowArticle">
        <component :is="Component" :key="$route.path"></component>
      </KeepAlive>
    </RouterView>
  </div>
</template>

<style scoped>

</style>