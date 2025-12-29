from nlsh.intents.fs import CopyIntent, MkdirIntent, MoveIntent, TrashIntent
from nlsh.interpret.rules_fs import parse_fs_nl


def test_parse_move_cut_paste() -> None:
    intent = parse_fs_nl("cut folder_1/file_1.txt and paste it in folder_2")
    assert isinstance(intent, MoveIntent)
    assert str(intent.src) == "folder_1/file_1.txt"
    assert str(intent.dst) == "folder_2"

    intent2 = parse_fs_nl("move a.txt to b")
    assert isinstance(intent2, MoveIntent)


def test_parse_copy_mkdir_trash() -> None:
    intent = parse_fs_nl("copy a.txt to b")
    assert isinstance(intent, CopyIntent)

    intent2 = parse_fs_nl("create folder folder_2")
    assert isinstance(intent2, MkdirIntent)

    intent3 = parse_fs_nl("delete a.txt")
    assert isinstance(intent3, TrashIntent)
