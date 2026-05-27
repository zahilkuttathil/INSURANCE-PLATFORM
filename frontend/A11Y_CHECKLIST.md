# Accessibility Checklist

- Added `eslint-plugin-jsx-a11y` and dev-time `axe-core/react` integration.
- Verified tap targets on voice, upload, notification and navigation controls are at least 48px; microphone is 72px.
- Added aria labels/live regions for streaming chat, transcript updates, notifications and activity feed.
- Added Jest axe smoke tests for Button, Modal and ClaimList with zero violations.
- Lighthouse was not run in this environment because a production browser server was not kept running; use `npm run lighthouse` after `npm run build && npm start`.
