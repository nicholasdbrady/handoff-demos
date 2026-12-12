<script setup lang="ts">
defineProps<{
  status: string
  scenario: string
  benefit: string
  file?: string
}>()
</script>

<template>
  <div class="slidev-layout release-note">
    <header class="rn-head">
      <slot />
      <span class="badge">{{ status }}</span>
    </header>
    <dl class="rn-facts">
      <div><dt>Scenario</dt><dd>{{ scenario }}</dd></div>
      <div><dt>Benefit</dt><dd>{{ benefit }}</dd></div>
    </dl>
    <div class="rn-body" :class="{ 'rn-wide': !$slots.diagram }">
      <div class="rn-code">
        <p v-if="file" class="rn-file">{{ file }}</p>
        <slot name="code" />
        <slot name="caption" />
      </div>
      <figure v-if="$slots.diagram" class="rn-diagram">
        <slot name="diagram" />
      </figure>
    </div>
  </div>
</template>
