let recordingWindow: Window | null = null

export function focusRecordingApp(allowOpen: boolean): boolean {
  if (recordingWindow && !recordingWindow.closed) {
    recordingWindow.focus()
    return true
  }
  recordingWindow = null
  if (!allowOpen) return false
  recordingWindow = window.open('http://127.0.0.1:7867', '_blank')
  if (recordingWindow) recordingWindow.opener = null
  return recordingWindow !== null
}
