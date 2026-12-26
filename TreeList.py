"""Part A starter for the AVL tree list assignment.

Use Python 3.15.2. Complete the constructors and implement each method
marked with pass. Keep the supplied method signatures and fields. You may add
helper methods and fields.
"""

# username1 - university username of the first student
# id1       - ID number of the first student
# name1     - full name of the first student
# username2 - university username of the second student, if applicable
# id2       - ID number of the second student, if applicable
# name2     - full name of the second student, if applicable


class AVLNode:
    """A real AVL node or the shared virtual node."""

    def __init__(self, value: str | None):
        """Store value and initialize the node's links, height, and size."""
        self.value = value
        self.left = None
        self.right = None
        self.parent = None
        self.height = -1
        self.size = 0
        # TODO Set the links, height, and size for your real and virtual nodes.

    def is_real_node(self) -> bool:
        """Return True for a real node and False for the virtual node."""
        return self.value is not None


class TreeList:
    """A zero-indexed list backed by an AVL tree."""

    def __init__(self, is_lazy: bool):
        """Initialize an empty tree with one shared virtual node."""
        if not isinstance(is_lazy, bool):
            raise TypeError("is_lazy must be a boolean")
        self.is_lazy = is_lazy
        self.root = None
        

    def length(self) -> int:
        """Return the number of items."""
        return self._length

    def retrieve(self, i: int) -> tuple[AVLNode | None, int]:
        """Return (node, search_time), searching from the root."""
        self._check_index_type(i)
        if self.is_lazy:
            return self.finger_retrieve(i)
        if self.root is None:
            return None, 1

        current = self.root
        index = i
        search_time = 0
        while current.is_real_node():
            search_time += 1
            left_size = self._node_size(current.left)
            if index < left_size:
                current = current.left
            elif index == left_size:
                return current, search_time
            else:
                index -= left_size + 1
                current = current.right
        return None, search_time + 1

    def finger_retrieve(self, i: int) -> tuple[AVLNode | None, int]:
        """Return (node, search_time) starting from the first node."""
        self._check_index_type(i)
        current = self.first()
        if current is None:
            return None, 1

        search_time = 0
        index = 0
        while current is not None:
            search_time += 1
            if index == i:
                return current, search_time
            if index > i:
                return None, search_time + 1

            if current.right.is_real_node():
                current = current.right
                while current.left.is_real_node():
                    current = current.left
            else:
                while current.parent is not None and current is current.parent.right:
                    current = current.parent
                current = current.parent
            index += 1
        return None, search_time + 1

    def insert(self, i: int, s: str) -> tuple[AVLNode, int, int, int, int]:
        """Insert value s at index i, starting the search at the root.

        Return (node, search_time, rotations, upwards_traversals, size_updates).
        The node in the result is the newly inserted node.
        """
        pass

    def finger_insert(self, i: int, s: str) -> tuple[AVLNode, int, int, int, int]:
        """Insert value s at index i, starting the search at the first node.

        Return the same five items as insert.
        """
        pass

    def delete(self, x: AVLNode):
        """Delete the given node by reference."""
        if not isinstance(x, AVLNode) or not x.is_real_node():
            raise TypeError("x must be a real AVLNode")
        current = x
        while current.parent is not None:
            current = current.parent
        if current is not self.root:
            raise ValueError("node is not in this tree")

        if not x.left.is_real_node() or not x.right.is_real_node():
            child = x.left if x.left.is_real_node() else x.right
            parent = x.parent
            self._replace_child(parent, x, child)
            rebalance_start = parent
        else:
            successor = x.right
            while successor.left.is_real_node():
                successor = successor.left
            if successor.parent is x:
                self._replace_child(x.parent, x, successor)
                successor.left = x.left
                successor.left.parent = successor
                rebalance_start = successor
            else:
                successor_parent = successor.parent
                self._replace_child(successor_parent, successor, successor.right)
                successor.right = x.right
                successor.right.parent = successor
                self._replace_child(x.parent, x, successor)
                successor.left = x.left
                successor.left.parent = successor
                rebalance_start = successor_parent

        self._length -= 1
        self._rebalance_after_delete(rebalance_start)
        x.left = x.right = self.virtual_node
        x.parent = None
        x.height = 0
        x.size = 1

    def list_to_array(self) -> list[str]:
        """Return values in index order."""
        values: list[str] = []
        stack: list[AVLNode] = []
        current = self.root
        while (current is not None and current.is_real_node()) or stack:
            while current is not None and current.is_real_node():
                stack.append(current)
                current = current.left
            current = stack.pop()
            if current.value is not None:
                values.append(current.value)
            current = current.right
        return values

    def first(self) -> AVLNode | None:
        """Return the first node, or None if empty."""
        current = self.root
        while current is not None and current.left.is_real_node():
            current = current.left
        return current

    def last(self) -> AVLNode | None:
        """Return the last node, or None if empty."""
        current = self.root
        while current is not None and current.right.is_real_node():
            current = current.right
        return current

    def get_root(self) -> AVLNode | None:
        """Return the root of the tree."""
        return self.root

    def get_height(self) -> int:
        """Return the tree height, or -1 if empty."""
        return self._node_height(self.root)

    def search(self, val: str) -> int:
        """Return the first index containing val, or -1 if absent."""
        if not isinstance(val, str):
            raise TypeError("value must be a string")
        stack: list[AVLNode] = []
        current = self.root
        index = 0
        while (current is not None and current.is_real_node()) or stack:
            while current is not None and current.is_real_node():
                stack.append(current)
                current = current.left
            current = stack.pop()
            if current.value == val:
                return index
            index += 1
            current = current.right
        return -1
