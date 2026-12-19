from pathlib import Path
import sys, json, subprocess, hashlib, urllib.request, concurrent.futures, tempfile, shutil
REV = "4334a025cfdfcbf10ed5d98d5f07914797e7c19f"
BASE = Path(__file__).resolve().parent
PATCH = BASE / "Ayu-iOS.patch"
FILES = [line[6:] for line in PATCH.read_text(encoding="utf8").splitlines() if line.startswith("+++ b/")]
HASHES = {
    "submodules/ChatListUI/Sources/ChatListController.swift": "eee676a0d9e6cf4564b277052e483c31b530c2585ba56d61aa8dc99f64981fb2",
    "submodules/TelegramPresentationData/Sources/PresentationData.swift": "a5f9213deea3be3ff3567656bdd454eb626c02e4e3b4fa74ed9d6f9785a7d066",
    "submodules/TelegramPresentationData/Sources/ChatPresentationData.swift": "a4a5a1dca43eba87a65bcd2b329f3ba23fa1f8534e97afe79448419d3d7235c0",
    "submodules/ChatListUI/Sources/Node/ChatListItemStrings.swift": "d0168ab66d2a5eb72ef0945212a7402634619e6a332ed99343b18de3d2142ac9",
    "submodules/TelegramUI/Sources/ChatHistoryEntriesForView.swift": "0be03dba4caacb2466ea9451ae471cfbaa426cbac999a444f2349dd6e8faecc9",
    "submodules/TelegramUI/Components/Chat/ChatMessageBubbleItemNode/Sources/ChatMessageBubbleItemNode.swift": "f9c7685797c55ae224d46d56dc7391659cdc80e543d32bcec061ba10aef875e6",
    "submodules/TelegramUI/Components/Chat/ChatMessageDateAndStatusNode/Sources/StringForMessageTimestampStatus.swift": "e98e072cd12473c77a740a4d90d37afc5d1a367f3fbcc0346253041e780d22b0",
    "submodules/BuildConfig/Sources/BuildConfig.m": "ef5d94e109857c7830082d10a9d3e019a23453ee44f36eb3b2a085558b21f028",
    "submodules/AuthorizationUI/Sources/AuthorizationSequenceController.swift": "49b96588b1340f22db254ac490e3a87cb92bb4a85e875f50ecc206291378e096",
    "submodules/TelegramUI/Sources/ChatController.swift": "bee4d7e1a9c439c32c213df31501932a22aa396e611b563adfd315ea30fb06a4",
    "submodules/ChatListUI/Sources/Node/ChatListItem.swift": "e68730dbd57a7ea6d5b27934b28bb4d94721b5d6e1849d3a8ea9f15364073351",
    "submodules/TelegramPresentationData/Sources/PresentationTheme.swift": "cc065b9d80288da487477a4af2a857ff98843cba983236582c3c61f14b423ea8",
    "submodules/TelegramUI/Sources/Chat/ChatControllerOpenMessageContextMenu.swift": "9e6dd4b7ef4bade37817ab92246984d8b257c08fe89febdc8de8b4fb76fa68dc",
    "submodules/TelegramUI/Sources/ChatInterfaceStateContextMenus.swift": "17c1dd21b7e5c814c03e75dbbbc2d896e8b8a93d8861396be913afe00ad7cd6d",
    "submodules/TelegramUI/Sources/ChatControllerForwardMessages.swift": "cda04dbc81dc27d07e1d1702296861ad682cb721255f3eb4e5ace5f46b474e9a",
    "submodules/TelegramUI/Sources/Chat/ChatControllerMediaRecording.swift": "43f517fe58d49ceffc3d876fb882490c74ef62e35b9fe5214396e26a84ef13b3",
    "submodules/TelegramUI/Components/Chat/ChatTextInputPanelNode/Sources/ChatTextInputPanelNode.swift": "0b65cfad66e7d670ccb46c7f00caa908435296b55871d6f4f854b43dfe0397be",
    "submodules/TelegramUI/Components/ChatList/ChatListV2Screen/Sources/ChatListV2Screen.swift": "b87aedab6e704ca58d68aff021eae49fb10391e781ca7c76effd8a8e9f964b5e"
}

def run(*args):
    print("+", *args, flush=True)
    subprocess.run(args, check=True, cwd=root)

def download(path):
    with urllib.request.urlopen(f"https://raw.githubusercontent.com/TelegramMessenger/Telegram-iOS/{REV}/{path}", timeout=40) as r:
        data = r.read()
    if hashlib.sha256(data).hexdigest() != HASHES[path]:
        raise ValueError(path)
    dest = root / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)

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
        run("python3","-u","build-system/Make/Make.py","build","--buildNumber=100001","--configurationPath=sim.json","--xcodeManagedCodesigning","--configuration=debug_arm64" if mode == "device" else "--configuration=debug_sim_arm64")
        product = root/"bazel-bin/Telegram/Telegram.ipa"
        if not product.is_file():
            raise FileNotFoundError(product)
        shutil.copyfile(product, BASE/("Ayu-Unsigned.ipa" if mode == "device" else "Ayu-Simulator.zip"))
