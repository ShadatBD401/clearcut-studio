# GitHub repository About panel

Use the following metadata for the repository's right-hand **About** panel.

## Description

> Desktop video/audio claim-resolution editor for creators working with media they own or are authorized to use.

## Suggested topics

- `video-editing`
- `audio-editing`
- `copyright-compliance`
- `ffmpeg`
- `pyside6`
- `python`
- `demucs`
- `media-tools`
- `rights-management`

## Apply with GitHub CLI

After authenticating with `gh auth login`, run:

```bash
gh repo edit ShadatBD401/clearcut-studio \
  --description "Desktop video/audio claim-resolution editor for creators working with media they own or are authorized to use." \
  --add-topic video-editing \
  --add-topic audio-editing \
  --add-topic copyright-compliance \
  --add-topic ffmpeg \
  --add-topic pyside6 \
  --add-topic python \
  --add-topic demucs \
  --add-topic media-tools \
  --add-topic rights-management
```

Alternatively, open the repository on GitHub, choose the gear icon beside **About**,
enter the description, and add the topics above.

The repository's GitHub connection used for code changes does not expose a
repository-About metadata write action, so this one metadata update must be
applied through GitHub's UI or GitHub CLI. The description and topics are
prepared here; they are not represented as already published.
