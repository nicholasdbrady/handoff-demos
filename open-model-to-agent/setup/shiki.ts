import { defineShikiSetup } from '@slidev/types'

// GitHub's default themes keep every token at or above 4.5:1 on the deck's
// raised code surface in light and dark (Broadcast frame contrast floor).
export default defineShikiSetup(() => ({
  themes: {
    dark: 'github-dark-default',
    light: 'github-light-default',
  },
}))
