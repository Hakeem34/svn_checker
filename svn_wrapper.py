import os
import sys
import subprocess
import locale
import ctypes


BLOCKED_COMMANDS = {
    "ci": "commit",
    "commit": "commit",
    "copy": "copy",
    "cp": "copy",
    "del": "delete",
    "delete": "delete",
    "import": "import",
    "lock": "lock",
    "mkdir": "mkdir",
    "move": "move",
    "mv": "move",
    "pd": "propdel",
    "pdel": "propdel",
    "pedit": "propedit",
    "pe": "propedit",
    "propdel": "propdel",
    "propedit": "propedit",
    "propset": "propset",
    "ps": "propset",
    "pset": "propset",
    "remove": "delete",
    "rename": "move",
    "ren": "move",
    "rm": "delete",
    "unlock": "unlock",
}
GLOBAL_OPTIONS_WITH_VALUES = {
    "--accept",
    "--change",
    "--config-dir",
    "--config-option",
    "--password",
    "--revision",
    "--username",
    "-c",
    "-r",
}


def get_subcommand(args: list[str]) -> str | None:
    index = 0
    while index < len(args):
        argument = args[index]
        if argument in GLOBAL_OPTIONS_WITH_VALUES:
            index += 2
            continue
        if argument.startswith("-"):
            index += 1
            continue
        return argument.casefold()
    return None



def check_environment(out):
    print("=== Encoding ===", file=out)
    print("locale:", locale.getpreferredencoding(False), file=out)
    print("filesystem:", sys.getfilesystemencoding(), file=out)
    print("ACP:", ctypes.windll.kernel32.GetACP(), file=out)
    print("ConsoleCP:", ctypes.windll.kernel32.GetConsoleCP(), file=out)
    print("ConsoleOutputCP:",
          ctypes.windll.kernel32.GetConsoleOutputCP(), file=out)

    print("=== Environment ===", file=out)
    for key in (
        "LANG",
        "LC_ALL",
        "LC_CTYPE",
        "APR_LOCALE_CHARSET",
        "PYTHONUTF8",
        "PYTHONIOENCODING",
        "PYTHONLEGACYWINDOWSSTDIO",
    ):
        print(f"{key}: {os.getenv(key)}", file=out)

    print("=== SVN command line ===", file=out)
    print(subprocess.list2cmdline(["svn.exe", *sys.argv[1:]]), file=out)


def check_io(args: list[str], out_file):
    print("=== stdio ===", file=out_file)
    print(sys.executable, file=out_file)
    print("stdin:", sys.stdin.encoding, sys.stdin.isatty(), file=out_file)
    print("stdout:", sys.stdout.encoding, sys.stdout.isatty(), file=out_file)
    print("UTF-8 mode:", sys.flags.utf8_mode, file=out_file)
    print(f"日本語を表示：{args}", file=out_file)



def main() -> int:
    args = sys.argv[1:]
    check_environment(sys.stdout)
    check_io(args, sys.stdout)
    with open("svn_wrapper.log", "w", encoding="utf-8") as log_file:
        check_environment(log_file)
        check_io(args, log_file)
    subcommand = get_subcommand(args)
    blocked_as = BLOCKED_COMMANDS.get(subcommand) if subcommand else None
    if blocked_as:
        print(
            f"Blocked repository-changing command: {blocked_as}",
            file=sys.stderr,
        )
        return 2

    result = subprocess.run(["svn.exe", *args], check=False)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())