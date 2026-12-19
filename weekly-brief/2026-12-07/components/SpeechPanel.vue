<script setup lang="ts">
import { ref } from 'vue'
import { focusRecordingApp } from '../src/speech-window'
import { useRuntime } from '../src/runtime'

const props = defineProps<{ closing?: boolean }>()
const { liveAvailable } = useRuntime()
const message = ref('')
function openApp() {
  if (!liveAvailable.value) return
  message.value = focusRecordingApp(!props.closing) ? '' : props.closing
    ? 'Switch to your existing Gradio recording tab. This slide will not open a replacement or reload it.'
    : 'Allow the app tab to open, then try again. No microphone or recording has been started.'
}
</script>

<template>
  <section class="speech-panel">
    <div class="speech-primary">
      <h2>{{ closing ? 'Stop. Finalize. Preserve.' : 'Open the recipe. Start the audio.' }}</h2>
      <p v-if="!closing">Incremental captions in the real Gradio app. Recording stays in its own tab while we move through the show.</p>
      <p v-else>Return to the same recording session. Stop before transcribing, keep the audio, and inspect the final words.</p>
      <div class="controls">
        <button :disabled="!liveAvailable" @click="openApp">
          {{ closing ? 'Return to the recording app' : 'Open the transcription app' }}
        </button>
        <a v-if="!closing" class="button secondary" href="https://github.com/microsoft-foundry/forgebook/blob/main/notebooks/mai-transcribe-2.ipynb" target="_blank" rel="noopener noreferrer">
          Inspect the Forgebook recipe
        </a>
      </div>
      <p v-if="message" class="demo-error" role="status">{{ message }}</p>
      <p class="caption">The app owns the microphone and recording. This slide never starts, stops or clears audio.</p>
    </div>
    <div class="speech-checklist">
      <h2>{{ closing ? 'Full-feature file run' : 'Before recording' }}</h2>
      <ol v-if="!closing">
        <li>Choose approved program audio.</li>
        <li>Check both host and guest are audible.</li>
        <li>Start captions and recording explicitly.</li>
        <li>Keep the app tab and service running.</li>
      </ol>
      <ol v-else>
        <li>Select MAI-Transcribe-2 or 2.5.</li>
        <li>Enable diarization, timestamps and phrases.</li>
        <li>Measure the full wait, including upload.</li>
        <li>Inspect anonymous speaker turns.</li>
      </ol>
    </div>
  </section>
</template>
