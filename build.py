from pathlib import Path
import sys, json, subprocess, hashlib, urllib.request, concurrent.futures, tempfile, shutil
REV = "4334a025cfdfcbf10ed5d98d5f07914797e7c19f"
BASE = Path(__file__).resolve().parent
PATCH = BASE / "Ayu-iOS.patch"
patch_text = PATCH.read_text(encoding="utf8")
assert patch_text.count('button.setTitle("✦  Ayu"') == 2
assert patch_text.count('button.accessibilityLabel = "Оформление Ayu"') == 2
for line in patch_text.splitlines():
    if not line.startswith("+") or line.isascii():
        continue
    try:
        recovered = line.encode("cp1251").decode("utf8")
    except UnicodeError:
        continue
    if recovered != line:
        raise ValueError("Text encoding error in added source")
FILES = [line[6:] for line in PATCH.read_text(encoding="utf8").splitlines() if line.startswith("+++ b/")]
JREV = "9310c218dcab1a28bced9382088135b43ee646e9"
HASHES = {
    "submodules/ChatListUI/Sources/ChatListController.swift": "bd79a7eb408c2a28af7a8680e80bc0721c6cc807e03e6febfb98ca2e00733d1e",
    "submodules/TelegramPresentationData/Sources/PresentationData.swift": "a5f9213deea3be3ff3567656bdd454eb626c02e4e3b4fa74ed9d6f9785a7d066",
    "submodules/TelegramPresentationData/Sources/ChatPresentationData.swift": "a4a5a1dca43eba87a65bcd2b329f3ba23fa1f8534e97afe79448419d3d7235c0",
    "submodules/ChatListUI/Sources/Node/ChatListItemStrings.swift": "fbef862471cfda92b79716e609a093238855d3990c5ef299b43f08b62662dcf0",
    "submodules/TelegramUI/Sources/ChatHistoryEntriesForView.swift": "6b0be1a5477c025be4f6325c34967311c3ef27ce893054479322f5cf45628991",
    "submodules/TelegramUI/Components/Chat/ChatMessageBubbleItemNode/Sources/ChatMessageBubbleItemNode.swift": "cbd3014e26e35ad3b28b48f80a7c168d5676b8121a3fda6b60da8950873f7303",
    "submodules/TelegramUI/Components/Chat/ChatMessageDateAndStatusNode/Sources/StringForMessageTimestampStatus.swift": "cd3781649c8331039a58f5e3d7d000a0acf32f8fd9daabc1ccd156569a130ef0",
    "submodules/BuildConfig/Sources/BuildConfig.m": "f550ae5881d7ff75944c29235f23e46427648d1f08a26cbf574ac1972e03986e",
    "submodules/AuthorizationUI/Sources/AuthorizationSequenceController.swift": "49b96588b1340f22db254ac490e3a87cb92bb4a85e875f50ecc206291378e096",
    "submodules/TelegramUI/Sources/ChatController.swift": "cf4789277c0fc8dc44ea3524f9377059e68dc764669d77601dffc1579c91bf97",
    "submodules/ChatListUI/Sources/Node/ChatListItem.swift": "e68730dbd57a7ea6d5b27934b28bb4d94721b5d6e1849d3a8ea9f15364073351",
    "submodules/TelegramPresentationData/Sources/PresentationTheme.swift": "0460720fe38332286feacd1d4c3e6fa96fe812a511a8ada457ad031dce867c7f",
    "submodules/TelegramUI/Sources/Chat/ChatControllerOpenMessageContextMenu.swift": "9e6dd4b7ef4bade37817ab92246984d8b257c08fe89febdc8de8b4fb76fa68dc",
    "submodules/TelegramUI/Sources/ChatInterfaceStateContextMenus.swift": "77cc3d003e7341af1d4d5c52515bdbd76e2ad4b356e56acc96888b1a3b98ad22",
    "submodules/TelegramUI/Sources/ChatControllerForwardMessages.swift": "a99a941f18d6c656714369ff0a52351ef2643785b70cc750ded309f39b19dc47",
    "submodules/TelegramUI/Sources/Chat/ChatControllerMediaRecording.swift": "81c531c446aa00f7ca8be56468429e4bfffc4ef2262040bed8d97b0a946a6c89",
    "submodules/TelegramUI/Components/Chat/ChatTextInputPanelNode/Sources/ChatTextInputPanelNode.swift": "330d45baa99284652c25939c67b69e738ba621a23032ccc61fbf2f5b91773996",
    "submodules/TelegramUI/Components/ChatList/ChatListV2Screen/Sources/ChatListV2Screen.swift": "b87aedab6e704ca58d68aff021eae49fb10391e781ca7c76effd8a8e9f964b5e",
    "submodules/TelegramUI/Sources/JerkgramAnalyticsV3Bridge.swift": "1595289c3dd1dcf0909be61bf495621d6a75ec4014711b75b939fa5b4b54ee79",
    "submodules/InvisibleInkDustNode/Sources/InvisibleInkDustNode.swift": "01d4a14b800d4ffd82b19cea8a696a0679be9c999cf1ea618c55b589abb853b9",
    "submodules/TelegramUI/Components/EntityKeyboard/Sources/GifPagerContentComponent.swift": "6bcaac9cd0e8d568b2d14f0d572a78b91ba9710b9a6b72f4e1b2ada6db8fc6e2",
    "submodules/TelegramUI/Components/ChatEntityKeyboardInputNode/Sources/ChatEntityKeyboardInputNode.swift": "517247a702199e7278bd1c83fd7159dbf23789846e4ccdb50f4b92e8c10908bf",
    "submodules/LegacyComponents/Sources/TGVideoMessageCaptureController.m": "cd0149ed04e2a675e107e3c70bf5f236395441fc56feac250f7bd15a6ef845e3",
    "submodules/SettingsUI/Sources/Stickers/InstalledStickerPacksController.swift": "e73eb908a799dba06dcf9690d0429d3c2708bf8b3e028dfe536a0559948436e7",
    "submodules/PremiumUI/Sources/JerkgramLocalPremiumScreen.swift": "dcf69550c43eaa9246219907b1c5004180a0c7c41c35a960a2f8bf3c74315fa1",
    "submodules/TelegramUI/Sources/AppDelegate.swift": "0d54e0dade1fbed1407195ca587f2b192c6e4c88add0b8bf45de064219da3abb"
}

def run(*args):
    print("+", *args, flush=True)
    subprocess.run(args, check=True, cwd=root)

def download(path):
    with urllib.request.urlopen(f"https://raw.githubusercontent.com/jerkgram/Jerkgram-iOS/{JREV}/{path}", timeout=40) as r:
        data = r.read()
    if hashlib.sha256(data).hexdigest() != HASHES[path]:
        raise ValueError(path)
    dest = root / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)

def register_legacy_files(filename, names):
    path=root/"submodules/Postbox"/filename
    lines=path.read_text().splitlines()
    header=[line for line in lines if not line.strip() or line.startswith("#")]
    existing=set(lines)-set(header)
    assert all((root/name).is_file() for name in names)
    path.write_text("\n".join(header+sorted(existing.union(names)))+"\n")

if __name__ == "__main__":
    mode = sys.argv[1]
    assert mode in ("panel", "simulator", "device", "verify")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        if mode in ("simulator", "device"):
            run("git","init","-q")
            run("git","remote","add","origin","https://github.com/TelegramMessenger/Telegram-iOS.git")
            run("git","fetch","--depth=1","origin",REV)
            run("git","checkout","--detach","FETCH_HEAD")
            # The release snapshot does not include gitlinks. Keep the exact upstream submodule pins.
            run("git","fetch","--depth=1","https://github.com/jerkgram/Jerkgram-iOS.git",JREV)
            metadata=json.loads(subprocess.check_output(["git","show",JREV+":JERKGRAM_RELEASE.json"],cwd=root))
            assert metadata["upstream"]["commit"] == REV and metadata["jerkgramVersion"] == "1.3.1"
            changes=subprocess.check_output(["git","diff","--no-renames","--diff-filter=AM","--name-only","-z",REV,JREV],cwd=root).split(b"\0")
            overlay=[p for p in changes if p.startswith((b"Telegram/", b"submodules/", b"third-party/"))]
            assert len(overlay)>300
            subprocess.run(["git","--literal-pathspecs","checkout",JREV,"--pathspec-from-file=-","--pathspec-file-nul"],cwd=root,input=b"\0".join(overlay)+b"\0",check=True)
            run("git","checkout",JREV,"--","JERKGRAM_RELEASE.json","THIRD_PARTY_NOTICES.md","LICENSE")
        else:
            with concurrent.futures.ThreadPoolExecutor(7) as pool:
                list(pool.map(download, HASHES))
        run("git","apply","--check",str(PATCH))
        run("git","apply",str(PATCH))
        if mode == "verify":
            run("git","apply","--reverse","--check",str(PATCH))
            sys.exit(0)
        run("xcodebuild","-version")
        run("xcrun","swiftc","-frontend","-parse",*[f for f in FILES if f.endswith(".swift")])
        sdk = subprocess.check_output(["xcrun","--sdk","iphonesimulator","--show-sdk-path"],text=True).strip()
        run("xcrun","swiftc","-typecheck","-swift-version","5","-sdk",sdk,"-target","arm64-apple-ios15.0-simulator",FILES[0])
        if mode == "panel":
            sys.exit(0)
        run("git","submodule","update","--init","--recursive","--jobs","4")
        # Jerkgram's legacy UI components use these existing Postbox imports. Keep all other checks.
        register_legacy_files("AllowedImporters.txt", ['submodules/SettingsUI/Sources/GhostBase/GhostBaseSettingsController.swift', 'submodules/SettingsUI/Sources/Jerkgram/JerkgramArchiveFlowController.swift', 'submodules/SettingsUI/Sources/Jerkgram/JerkgramPremiumSettingsHeaderItem.swift', 'submodules/SettingsUI/Sources/Themes/ThemeSettingsAppIconItem.swift', 'submodules/TelegramUI/Components/PeerInfo/PeerInfoPanes/Sources/Panes/GhostBaseProfileReportPaneNode.swift', 'submodules/TelegramUI/Components/PeerInfo/PeerInfoScreen/Sources/GhostBaseProfileFullscreenBackground.swift', 'submodules/TelegramUI/Sources/ChatControllerForwardMessages.swift', 'submodules/TelegramUI/Sources/ChatInterfaceStateContextMenus.swift', 'submodules/TelegramUI/Sources/ChatInterfaceStateInputPanels.swift', 'submodules/TelegramUI/Sources/ChatSearchTitleAccessoryPanelNode.swift', 'submodules/TelegramUI/Sources/JerkgramSavedTagsController.swift'])
        register_legacy_files("AllowedPostboxAccess.txt", ['submodules/SettingsUI/Sources/GhostBase/GhostBaseSettingsController.swift', 'submodules/TelegramUI/Sources/ChatHistoryViewForLocation.swift'])
        run("df","-h",".")
        config = json.loads((root/"build-system/template_minimal_development_configuration.json").read_text())
        config.update(api_id="1",api_hash="0"*32,team_id="AAAAAAAAAA",bundle_id="org.ayudemo.Telegram")
        (root/"sim.json").write_text(json.dumps(config))
        # Make.py only exposes --disableProvisioningProfiles for generateProject.
        make = root / "build-system/Make/Make.py"
        source = make.read_text()
        marker = "    bazel_command_line.set_configuration(arguments.configuration)"
        assert marker in source
        if mode == "device":
            # Offline packaging only, with no embedded profile and no signature.
            rules = root/"build-system/bazel-rules/rules_apple/apple/internal"
            descriptor = rules/"rule_support.bzl"
            descriptor.write_text(descriptor.read_text().replace("requires_signing_for_device = True,", "requires_signing_for_device = False,"))
            profile = rules/"partials/provisioning_profile.bzl"
            part = profile.read_text()
            begin = part.index("        fail(", part.index("    if not profile_artifact:"))
            end = part.index("    # Create intermediate file", begin)
            profile.write_text(part[:begin] + "        return struct(bundle_files = [])\n\n" + part[end:])
            source = source.replace("combined_arguments += self.common_build_args", "combined_arguments += self.common_build_args + ['--features=disable_legacy_signing']")
        make.write_text(source.replace(marker, marker + "\n    bazel_command_line.set_disable_provisioning_profiles()"))
        run("python3","-u","build-system/Make/Make.py","build","--buildNumber=100005","--continueOnError","--configurationPath=sim.json","--xcodeManagedCodesigning","--configuration=debug_arm64" if mode == "device" else "--configuration=debug_sim_arm64")
        product = root/"bazel-bin/Telegram/Telegram.ipa"
        if not product.is_file():
            raise FileNotFoundError(product)
        shutil.copyfile(product, BASE/("Ayu-Unsigned.ipa" if mode == "device" else "Ayu-Simulator.zip"))
