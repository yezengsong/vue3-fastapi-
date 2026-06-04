<script setup lang="js">
const props = defineProps({
  error: String,
  isLoading: Boolean,
})
const emits = defineEmits(["refreshFun"]);
function refreshFun() {
  emits("refreshFun");
}
</script>

<template>
  <q-card v-if="props.error" class="error-state-card">
    <q-card-section>
      <div class="text-center">
        <q-icon name="error" size="48px" color="negative" />
        <div class="q-mt-md text-h6">Error</div>
      </div>
    </q-card-section>
    <q-separator />
    <q-card-section>
      <q-expansion-item
        :label="props.error"
        expand-icon="expand_more"
        expand-icon-class="q-mr-sm"
      >
      </q-expansion-item>
    </q-card-section>
    <q-card-actions align="center">
      <q-btn
        color="primary"
        label="Refresh"
        :loading="props.isLoading"
        @click="refreshFun"
      />
    </q-card-actions>
  </q-card>
</template>

<style scoped>
.error-state-card {
  margin: 16px;
}
</style>

