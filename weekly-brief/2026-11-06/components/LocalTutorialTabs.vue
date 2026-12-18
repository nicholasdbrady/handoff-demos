<script setup lang="ts">
import { ref } from 'vue'

const platforms = [
  { id: 'windows', label: 'Windows' },
  { id: 'macos', label: 'macOS' },
  { id: 'linux', label: 'Linux' },
] as const
type Platform = (typeof platforms)[number]['id']
const selected = ref<Platform>('windows')
const buttons = ref<HTMLButtonElement[]>([])

function navigate(event: KeyboardEvent, index: number) {
  let next: number
  if (event.key === 'ArrowRight') next = (index + 1) % platforms.length
  else if (event.key === 'ArrowLeft') next = (index + platforms.length - 1) % platforms.length
  else if (event.key === 'Home') next = 0
  else if (event.key === 'End') next = platforms.length - 1
  else return
  event.preventDefault()
  event.stopPropagation()
  selected.value = platforms[next].id
  buttons.value[next]?.focus()
}
</script>

<template>
  <div class="local-platforms">
    <div role="tablist" aria-label="Tutorial platform" class="local-platform-tabs">
      <button
        v-for="(platform, index) in platforms"
        :id="`local-tab-${platform.id}`"
        :key="platform.id"
        ref="buttons"
        type="button"
        role="tab"
        :aria-selected="selected === platform.id"
        :aria-controls="`local-panel-${platform.id}`"
        :tabindex="selected === platform.id ? 0 : -1"
        @click="selected = platform.id"
        @keydown="navigate($event, index)"
      >
        {{ platform.label }}
      </button>
    </div>
    <div
      v-for="platform in platforms"
      v-show="selected === platform.id"
      :id="`local-panel-${platform.id}`"
      :key="platform.id"
      role="tabpanel"
      :aria-labelledby="`local-tab-${platform.id}`"
      tabindex="0"
    >
      <slot :name="platform.id" />
    </div>
  </div>
</template>
