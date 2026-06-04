<script setup lang="js">
import { gotoBack } from "@/router/my-router";
import { QToolbar, QToolbarTitle, QBtn } from 'quasar';

const props = defineProps({
  title:String
})
</script>

<template>
  <q-toolbar color="primary" class="my-navbar">
    <q-btn
      flat
      dense
      round
      icon="arrow_back"
      aria-label="Back"
      @click="gotoBack"
    />
    <q-toolbar-title>
      {{ props.title }}
    </q-toolbar-title>
    <div>
      <slot name="right"></slot>
    </div>
  </q-toolbar>
</template>

<style scoped>
.my-navbar {
  position: sticky;
  top: 0;
  z-index: 1000;
}
</style>