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
        self.left: AVLNode | None = None
        self.right: AVLNode | None = None
        self.parent: AVLNode | None = None
        self.height = -1 if value is None else 0
        self.size = 0 if value is None else 1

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
        self.virtual_node = AVLNode(None)
        self.root: AVLNode | None = None
        self._length = 0

    @staticmethod
    def _node_size(node: AVLNode | None) -> int:
        return 0 if node is None or not node.is_real_node() else node.size

    @staticmethod
    def _node_height(node: AVLNode | None) -> int:
        return -1 if node is None or not node.is_real_node() else node.height

    def _update(self, node: AVLNode, update_size: bool = True) -> None:
        if update_size:
            node.size = 1 + self._node_size(node.left) + self._node_size(node.right)
        node.height = 1 + max(
            self._node_height(node.left), self._node_height(node.right)
        )

    def _replace_child(
        self,
        parent: AVLNode | None,
        old_child: AVLNode,
        new_child: AVLNode,
    ) -> None:
        if parent is None:
            self.root = new_child if new_child.is_real_node() else None
        elif parent.left is old_child:
            parent.left = new_child
        elif parent.right is old_child:
            parent.right = new_child
        else:
            raise ValueError("node is not a child of its recorded parent")
        if new_child.is_real_node():
            new_child.parent = parent

    def _rotate_left(self, pivot: AVLNode) -> AVLNode:
        promoted = pivot.right
        if promoted is None or not promoted.is_real_node():
            raise ValueError("left rotation requires a right child")

        transfer = promoted.left
        self._replace_child(pivot.parent, pivot, promoted)
        promoted.left = pivot
        pivot.parent = promoted
        pivot.right = transfer
        if transfer is not None and transfer.is_real_node():
            transfer.parent = pivot
        self._update(pivot)
        self._update(promoted)
        return promoted

    def _rotate_right(self, pivot: AVLNode) -> AVLNode:
        promoted = pivot.left
        if promoted is None or not promoted.is_real_node():
            raise ValueError("right rotation requires a left child")

        transfer = promoted.right
        self._replace_child(pivot.parent, pivot, promoted)
        promoted.right = pivot
        pivot.parent = promoted
        pivot.left = transfer
        if transfer is not None and transfer.is_real_node():
            transfer.parent = pivot
        self._update(pivot)
        self._update(promoted)
        return promoted

    def _rebalance_after_insert(self, node: AVLNode) -> tuple[int, int, int]:
        rotations = 0
        upwards_traversals = 0
        size_updates = 0
        left_spine: set[AVLNode] = set()
        spine_node = self.root
        while spine_node is not None and spine_node.is_real_node():
            left_spine.add(spine_node)
            spine_node = spine_node.left

        current: AVLNode | None = node
        while current is not None and current.is_real_node():
            old_height = current.height
            left_height = self._node_height(current.left)
            right_height = self._node_height(current.right)
            new_height = 1 + max(left_height, right_height)
            balance = left_height - right_height

            if balance > 1:
                if self._node_height(current.left.left) < self._node_height(
                    current.left.right
                ):
                    self._rotate_left(current.left)
                    rotations += 1
                top = self._rotate_right(current)
                rotations += 1
                current = top.parent
                break
            if balance < -1:
                if self._node_height(current.right.right) < self._node_height(
                    current.right.left
                ):
                    self._rotate_right(current.right)
                    rotations += 1
                top = self._rotate_left(current)
                rotations += 1
                current = top.parent
                break

            current.height = new_height
            if not self.is_lazy or current not in left_spine:
                current.size = 1 + self._node_size(current.left) + self._node_size(
                    current.right
                )
            parent = current.parent
            if new_height == old_height:
                current = parent
                break
            upwards_traversals += 1
            current = parent

        while current is not None and current.is_real_node():
            if not self.is_lazy or current not in left_spine:
                current.size = 1 + self._node_size(current.left) + self._node_size(
                    current.right
                )
                size_updates += 1
            current = current.parent
        if self.root is not None:
            self.root.parent = None
        return rotations, upwards_traversals, size_updates

    def _rebalance_after_delete(self, node: AVLNode | None) -> None:
        left_spine: set[AVLNode] = set()
        spine_node = self.root
        while spine_node is not None and spine_node.is_real_node():
            left_spine.add(spine_node)
            spine_node = spine_node.left

        current = node
        while current is not None and current.is_real_node():
            update_size = not self.is_lazy or current not in left_spine
            self._update(current, update_size)
            balance = self._node_height(current.left) - self._node_height(
                current.right
            )

            if balance > 1:
                if self._node_height(current.left.left) < self._node_height(
                    current.left.right
                ):
                    self._rotate_left(current.left)
                top = self._rotate_right(current)
            elif balance < -1:
                if self._node_height(current.right.right) < self._node_height(
                    current.right.left
                ):
                    self._rotate_right(current.right)
                top = self._rotate_left(current)
            else:
                top = current

            current = top.parent

        if self.root is not None:
            self.root.parent = None

    @staticmethod
    def _check_index_type(i: int) -> None:
        if isinstance(i, bool) or not isinstance(i, int):
            raise TypeError("index must be an integer")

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
        """Insert s at index i, starting the search at the root."""
        self._check_index_type(i)
        if not isinstance(s, str):
            raise TypeError("value must be a string")
        if i < 0 or i > self.length():
            raise IndexError("index out of range")
        if self.is_lazy:
            return self.finger_insert(i, s)

        node = AVLNode(s)
        node.left = node.right = self.virtual_node
        if self.root is None:
            self.root = node
            self._length += 1
            return node, 1, 0, 0, 0

        current = self.root
        index = i
        search_time = 0
        parent: AVLNode | None = None
        attach_left = False
        while current.is_real_node():
            search_time += 1
            parent = current
            left_size = self._node_size(current.left)
            if index <= left_size:
                attach_left = True
                current = current.left
            else:
                index -= left_size + 1
                attach_left = False
                current = current.right
        node.parent = parent
        if attach_left:
            parent.left = node
        else:
            parent.right = node
        self._length += 1
        rotations, upwards_traversals, size_updates = self._rebalance_after_insert(
            parent
        )
        return (
            node,
            search_time + 1,
            rotations,
            upwards_traversals,
            size_updates,
        )

    def finger_insert(self, i: int, s: str) -> tuple[AVLNode, int, int, int, int]:
        """Insert s at index i, starting the search at the first node."""
        self._check_index_type(i)
        if not isinstance(s, str):
            raise TypeError("value must be a string")
        if i < 0 or i > self.length():
            raise IndexError("index out of range")

        first = self.first()
        node = AVLNode(s)
        node.left = node.right = self.virtual_node
        if first is None:
            self.root = node
            self._length += 1
            return node, 1, 0, 0, 0

        if i == 0:
            first.left = node
            node.parent = first
            parent = first
            search_time = 2
        else:
            predecessor: AVLNode | None = None
            current: AVLNode | None = first
            index = 0
            while current is not None and index < i:
                predecessor = current
                if current.right.is_real_node():
                    current = current.right
                    while current.left.is_real_node():
                        current = current.left
                else:
                    while (
                        current.parent is not None
                        and current is current.parent.right
                    ):
                        current = current.parent
                    current = current.parent
                index += 1

            if predecessor is None:
                raise RuntimeError("could not locate the insertion position")
            if not predecessor.right.is_real_node():
                predecessor.right = node
                node.parent = predecessor
                parent = predecessor
            else:
                successor = predecessor.right
                while successor.left.is_real_node():
                    successor = successor.left
                successor.left = node
                node.parent = successor
                parent = successor
            search_time = i + 1

        self._length += 1
        rotations, upwards_traversals, size_updates = self._rebalance_after_insert(
            parent
        )
        return (
            node,
            search_time,
            rotations,
            upwards_traversals,
            size_updates,
        )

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
