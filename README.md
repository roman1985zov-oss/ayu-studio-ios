# Ayu Studio for iOS

Unofficial experimental user-interface patch for [Telegram-iOS](https://github.com/TelegramMessenger/Telegram-iOS/tree/4334a025cfdfcbf10ed5d98d5f07914797e7c19f). Includes the patch against that revision and a build script. Upstream code remains subject to its original licensing terms.

Run python3 build.py verify to validate the patch. The panel target checks Swift syntax and type-checks the editor against the iOS simulator SDK. The device target produces an unsigned local test archive with dummy API values. It requires macOS, Xcode 27.1 and the pinned upstream dependencies.

No user data or live credentials are needed for these builds. Replace recipient.pem with your own public RSA key before running a device workflow in a fork. The corresponding private key must remain offline. The repository does not distribute a configured messaging client.
