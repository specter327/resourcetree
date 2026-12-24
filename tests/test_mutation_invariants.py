import pytest

from resourcetree import Asset, Container, ResourceTree


def test_detach_and_reattach_subtree_keeps_tree_index_consistent():
    root = Container("root")
    branch = Container("branch", parent=root)
    leaf = Asset("leaf", parent=branch)
    tree = ResourceTree(roots=[root])

    assert tree.get(branch.uid) is branch
    assert tree.get(leaf.uid) is leaf

    assert root.remove_child(branch)
    assert branch.parent is None
    assert leaf.parent is branch
    assert branch.tree is None
    assert leaf.tree is None
    assert tree.get(branch.uid) is None
    assert tree.get(leaf.uid) is None
    assert len(tree) == 1

    replacement = Container("replacement")
    tree.add_root(replacement)
    replacement.append_child(branch)

    assert branch.parent is replacement
    assert branch.tree is tree
    assert leaf.tree is tree
    assert tree.get(branch.uid) is branch
    assert tree.get(leaf.uid) is leaf
    assert len(tree) == 4


def test_failed_root_registration_does_not_partially_attach_any_node():
    first = Container("first", uid="first")
    first_leaf = Asset("leaf", uid="leaf", parent=first)
    duplicate = Asset("duplicate", uid="leaf")
    tree = ResourceTree()

    with pytest.raises(ValueError, match="duplicate"):
        tree.add_roots([first, duplicate])

    assert tree.roots == ()
    assert len(tree) == 0
    assert first.tree is None
    assert first_leaf.tree is None
    assert duplicate.tree is None
    assert first_leaf.parent is first


def test_removing_one_root_does_not_disturb_other_root_identity_and_order():
    first = Container("first")
    first_child = Asset("first-child", parent=first)
    second = Container("second")
    second_child = Asset("second-child", parent=second)
    third = Asset("third")
    tree = ResourceTree(roots=[first, second, third])

    assert tree.remove_root(second)

    assert tree.roots == (first, third)
    assert list(tree.walk()) == [first, first_child, third]
    assert tree.get(first_child.uid) is first_child
    assert tree.get(second.uid) is None
    assert tree.get(second_child.uid) is None
    assert second.tree is None
    assert second_child.tree is None
    assert first.tree is tree
    assert third.tree is tree
