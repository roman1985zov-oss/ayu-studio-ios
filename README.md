# Ayu Studio for iOS

Unofficial experimental user-interface patch for [Telegram-iOS](https://github.com/TelegramMessenger/Telegram-iOS/tree/4334a025cfdfcbf10ed5d98d5f07914797e7c19f). Includes the patch against that revision and a build script. Upstream code remains subject to its original licensing terms.

Run python3 build.py verify to validate the patch. The panel target checks Swift syntax and type-checks the editor against the iOS simulator SDK. The device target produces an unsigned local test archive with dummy API values. It requires macOS, Xcode 27.1 and the pinned upstream dependencies.

No user data or live credentials are needed for these builds. Replace recipient.pem with your own public RSA key before running a device workflow in a fork. The corresponding private key must remain offline. The repository does not distribute a configured messaging client.

## Combined build

This branch combines Ayu Studio and the public [Jerkgram v1.3.1 source](https://github.com/jerkgram/Jerkgram-iOS/tree/9310c218dcab1a28bced9382088135b43ee646e9) on the matching Telegram 13.5 base. See [third-party notices](https://github.com/jerkgram/Jerkgram-iOS/blob/9310c218dcab1a28bced9382088135b43ee646e9/THIRD_PARTY_NOTICES.md). The combined patch is provided under GPL-2.0-or-later. The upstream submodule pins are restored before building. Ayu appearance, preview, local configuration and chat controls are added to the modified client. Analytics defaults to off until enabled by the user.
## Native plugin adaptations

The optional modules in this edition are independent iOS implementations of selected features from Flat Spoilers (iamfatalplugin), GIF Multi-Select (Ilya_V52), Circle Flash Color (plugi_dev / Pluginarium) and Sticker Pack Manager (palas_si). No Android runtime or external script loading is included. The pack tools cover installed packs and do not implement the original plugin's complete media conversion and cloning feature set.
