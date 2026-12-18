<script setup lang="ts">
defineProps<{
  status: string
  scenario: string
  benefit: string
}>()
</script>

<template>
  <div class="slidev-layout release-note">
    <slot />
    <div class="rn-head">
      <p class="badge">{{ status }}</p>
      <slot name="references" />
    </div>
    <dl class="rn-facts">
      <dt>Scenario</dt><dd>{{ scenario }}</dd>
      <dt>Benefit</dt><dd>{{ benefit }}</dd>
    </dl>
    <v-switch v-if="$slots.diagram">
      <template #0>
        <slot name="code" />
        <slot name="caption" />
      </template>
      <template #1>
        <figure class="rn-diagram">
          <slot name="diagram" />
        </figure>
      </template>
    </v-switch>
    <template v-else>
      <slot name="code" />
      <slot name="caption" />
    </template>
  </div>
</template>
