from tdtool.actions import load
from tdtool.actions import type_action
from tdtool.actions import filter as filter_action
from tdtool.actions import drop
from tdtool.actions import keep
from tdtool.actions import rename
from tdtool.actions import set_action
from tdtool.actions import sort_action
from tdtool.actions import merge
from tdtool.actions import summarize
from tdtool.actions import print_action
from tdtool.actions import save


def test_load_repr():
    r = repr(load.Load("data.csv"))
    assert "data.csv" in r


def test_type_repr():
    r = repr(type_action.Type("height", "FLOAT"))
    assert "height" in r
    assert "FLOAT" in r


def test_filter_repr():
    r = repr(filter_action.Filter("height", ">", 50))
    assert "height" in r
    assert ">" in r


def test_drop_repr():
    r = repr(drop.Drop("height"))
    assert "height" in r


def test_keep_repr():
    r = repr(keep.Keep(["name", "height"]))
    assert "name" in r
    assert "height" in r


def test_rename_repr():
    r = repr(rename.Rename("salary", "pay"))
    assert "salary" in r
    assert "pay" in r


def test_set_repr():
    r = repr(set_action.Set("annual", "salary", "*", 12))
    assert "annual" in r
    assert "salary" in r


def test_sort_repr():
    r = repr(sort_action.Sort("name", True))
    assert "name" in r


def test_merge_repr():
    r = repr(merge.Merge("depts", "department_id"))
    assert "depts" in r
    assert "department_id" in r


def test_summarize_repr():
    r = repr(summarize.Summarize([("COUNT", "name")]))
    assert "COUNT" in r
    assert "name" in r


def test_print_repr():
    r = repr(print_action.Print(5))
    assert "5" in r


def test_save_repr():
    r = repr(save.Save("out.csv"))
    assert "out.csv" in r
