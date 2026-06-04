<script setup lang="js">
import { useCounterStore } from "@/store/counter-store";
import { ref } from "vue";
import { storeToRefs } from "pinia";
import { gotoBack } from "@/router/my-router";
import { QToolbar, QToolbarTitle, QBtn, QList, QItem, QItemSection, QItemLabel, QToggle, QInput } from 'quasar';

const counterStore = useCounterStore()
const {articleCounter, commentCounter} = storeToRefs(counterStore)
const rangeVal = ref(counterStore.interval)
const articleCounterStatus = ref(counterStore.articleCounterEnabled)
const commentCounterStatus = ref(counterStore.commentCounterEnabled)

function statusChange() {
  counterStore.setCommentCounterEnabled(commentCounterStatus.value)
  counterStore.setArticleCounterEnabled(articleCounterStatus.value)
}
function intervalChange() {
  counterStore.setInterval(rangeVal.value)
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
      <q-toolbar-title>参数设置</q-toolbar-title>
    </q-toolbar>
  </div>

  <q-list separator>
    <q-item>
      <q-item-section>
        <q-item-label>开启评论自动刷新</q-item-label>
      </q-item-section>
      <q-item-section side>
        <q-toggle
          v-model="commentCounterStatus"
          color="deepskyblue"
          @update:model-value="statusChange"
        />
      </q-item-section>
    </q-item>

    <q-item>
      <q-item-section>
        <q-item-label caption>当前评论计数器值</q-item-label>
        <q-item-label>{{ commentCounter }}</q-item-label>
      </q-item-section>
    </q-item>

    <q-item>
      <q-item-section>
        <q-item-label>开启文章自动刷新</q-item-label>
      </q-item-section>
      <q-item-section side>
        <q-toggle
          v-model="articleCounterStatus"
          color="deepskyblue"
          @update:model-value="statusChange"
        />
      </q-item-section>
    </q-item>

    <q-item>
      <q-item-section>
        <q-item-label caption>当前文章计数器值</q-item-label>
        <q-item-label>{{ articleCounter }}</q-item-label>
      </q-item-section>
    </q-item>

    <q-item>
      <q-item-section>
        <q-item-label>设置刷新间隔 (ms)</q-item-label>
      </q-item-section>
      <q-item-section side>
        <q-input
          type="number"
          v-model="rangeVal"
          :max="20000"
          :min="100"
          step="100"
          @update:model-value="intervalChange"
          outlined
          dense
          style="width: 100px;"
        />
      </q-item-section>
    </q-item>
  </q-list>
</template>

<style scoped>
.my-navbar {
  position: sticky;
  top: 0;
  z-index: 1000;
}
</style>