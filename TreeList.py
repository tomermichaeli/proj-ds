"""Part A starter for the AVL tree list assignment.

Use Python 3.15.2. Complete the constructors and implement each method
marked with pass. Keep the supplied method
signatures and fields. You may add helper methods and fields.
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
        if value is None:
            self.height = -1
            self.size = 0
        else:
            self.height = 0
            self.size = 1

    def is_real_node(self) -> bool:
        """Return True for a real node and False for the virtual node."""
        return self.value is not None


class TreeList:
    """A zero-indexed list backed by an AVL tree.

    Eager trees maintain every subtree size. Lazy trees may leave the stored
    sizes on the left spine stale and use the finger methods for indexed
    retrieval and insertion.
    """

    def __init__(self, is_lazy: bool):
        """Initialize an empty tree with one shared virtual node."""
        # is_lazy is True for a lazy tree and False for an eager (not lazy) tree.
        self.is_lazy = is_lazy
        self.root = None
        self.virtual = AVLNode(None)
        

    def length(self) -> int:
        """Return the number of items."""
        if not self.is_lazy:
            if self.root is None:
                return 0
            return self.root.size

        else:
            count = 0
            current = self.root
            while current is not None and current.is_real_node():
                count += 1
                if current.right.is_real_node():
                    count += current.right.size
                current = current.left
            return count

    def retrieve(self, i: int) -> tuple[AVLNode | None, int]:
        """Return (node, search_time), searching from the root.

        For an invalid index, return None as the node and count the path
        through the virtual gap. An empty tree has search_time 1.
        """
        if self.root is None:
            return None, 1

        node = self.root
        search_time = 1
        while True:
            left_size = node.left.size if node.left.is_real_node() else 0
            if i < left_size:
                if not node.left.is_real_node():
                    return None, search_time + 1
                node = node.left
            elif i == left_size:
                return node, search_time
            else:
                i -= left_size + 1
                if not node.right.is_real_node():
                    return None, search_time + 1
                node = node.right
            search_time += 1

    def finger_retrieve(self, i: int) -> tuple[AVLNode | None, int]:
        """Return (node, search_time) for index i, starting at the first node.

        Use the same conventions as retrieve for missing indices and empty trees.
        """
        if self.root is None:
            return None, 1

        node = self.first()
        search_time = 1

        if i < 0:
            return None, search_time + 1

        # Every node we visit while climbing is on the left spine.
        # For the first node, its left child is virtual, so its index is 0.
        node_index = 0
        high = node.right.size if node.right.is_real_node() else 0

        # Climb up the left spine until `i` is inside `node`'s subtree.
        while i > high:
            parent = node.parent
            if parent is None:
                # i is >= tree length; failed search ends at the last real node's right virtual gap
                return None, search_time + 1
            node_index = high + 1
            right_size = parent.right.size if parent.right.is_real_node() else 0
            high = node_index + right_size
            node = parent
            search_time += 1

        # Now `node_index <= i <= high` (or we know i == node_index, or i is in node.right).
        # If i == node_index, we found it right on the left spine!
        if i == node_index:
            return node, search_time

        # Otherwise, i > node_index, so we step into node.right,
        # which is NEVER on the left spine (so all its `size` fields are valid).
        if not node.right.is_real_node():
            return None, search_time + 1

        i -= node_index + 1
        node = node.right
        search_time += 1

        # Standard rank search inside the valid right subtree.
        while True:
            left_size = node.left.size if node.left.is_real_node() else 0
            if i < left_size:
                if not node.left.is_real_node():
                    return None, search_time + 1
                node = node.left
            elif i == left_size:
                return node, search_time
            else:
                i -= left_size + 1
                if not node.right.is_real_node():
                    return None, search_time + 1
                node = node.right
            search_time += 1

    def insert(self, i: int, s: str) -> tuple[AVLNode, int, int, int, int]:
        """Insert value s at index i, starting the search at the root.

        Return (node, search_time, rotations, upwards_traversals, size_updates).
        The node in the result is the newly inserted node.
        """
        if self.root is None:
            x = AVLNode(s)
            x.left = x.right = self.virtual
            self.root = x
            return x, 1, 0, 0, 0

        node = self.root
        search_time = 1
        while True:
            left_size = node.left.size if node.left.is_real_node() else 0
            if i <= left_size:
                if not node.left.is_real_node():
                    parent, side = node, "left"
                    break
                node = node.left
            else:
                i -= left_size + 1
                if not node.right.is_real_node():
                    parent, side = node, "right"
                    break
                node = node.right
            search_time += 1

        x = AVLNode(s)
        x.left = x.right = self.virtual
        x.parent = parent
        if side == "left":
            parent.left = x
        else:
            parent.right = x
        search_time += 1  # the virtual child where the failed search ends
        rotations, upwards, size_updates = self._rebalance_after_insert(parent)
        return x, search_time, rotations, upwards, size_updates

    def finger_insert(self, i: int, s: str) -> tuple[AVLNode, int, int, int, int]:
        """Insert value s at index i, starting the search at the first node.

        Return the same five items as insert.
        """
        if self.root is None:
            x = AVLNode(s)
            x.left = x.right = self.virtual
            self.root = x
            return x, 1, 0, 0, 0

        # Start at the first node (on the left spine, left child is virtual).
        node = self.first()
        search_time = 1
        node_index = 0
        high = node.right.size if node.right.is_real_node() else 0

        # Climb up the left spine until the insertion gap i lies inside node's subtree
        # (valid insertion gaps in node's subtree are [node_index, high + 1]).
        while i > high + 1:
            parent = node.parent
            if parent is None:
                break
            node_index = high + 1
            right_size = parent.right.size if parent.right.is_real_node() else 0
            high = node_index + right_size
            node = parent
            search_time += 1

        # Decide where to go from `node` (which is on the left spine):
        if i <= node_index:
            # Since we stopped at the lowest left-spine node whose subtree covers gap i,
            # this only happens when i == 0 at `self.first()`, so `node.left` is virtual.
            parent, side = node, "left"
        else:
            # i > node_index, so insert into node's right subtree (never on the left spine).
            if not node.right.is_real_node():
                parent, side = node, "right"
            else:
                i -= node_index + 1
                node = node.right
                search_time += 1
                while True:
                    left_size = node.left.size if node.left.is_real_node() else 0
                    if i <= left_size:
                        if not node.left.is_real_node():
                            parent, side = node, "left"
                            break
                        node = node.left
                    else:
                        i -= left_size + 1
                        if not node.right.is_real_node():
                            parent, side = node, "right"
                            break
                        node = node.right
                    search_time += 1

        x = AVLNode(s)
        x.left = x.right = self.virtual
        x.parent = parent
        if side == "left":
            parent.left = x
        else:
            parent.right = x
        search_time += 1  # the virtual child where the failed search ends
        rotations, upwards, size_updates = self._rebalance_after_insert(parent)
        return x, search_time, rotations, upwards, size_updates

    def _rebalance_after_insert(self, node: AVLNode) -> tuple[int, int, int]:
        """Rebalance after insertion and return its three counters."""
        def is_on_left_spine(x: AVLNode) -> bool:
            # True iff every edge from x up to self.root is a left-child edge.
            curr = x
            while curr.parent is not None:
                if curr is not curr.parent.left:
                    return False
                curr = curr.parent
            return True

        def update(x: AVLNode, update_size: bool = True):
            left_height = x.left.height if x.left.is_real_node() else -1
            right_height = x.right.height if x.right.is_real_node() else -1
            x.height = max(left_height, right_height) + 1
            if update_size:
                left_size = x.left.size if x.left.is_real_node() else 0
                right_size = x.right.size if x.right.is_real_node() else 0
                x.size = left_size + right_size + 1

        def left_rotate(x: AVLNode):
            y, middle, parent = x.right, x.right.left, x.parent
            y.parent = parent
            if parent is None:
                self.root = y
            elif x is parent.left:
                parent.left = y
            else:
                parent.right = y
            y.left, x.parent, x.right = x, y, middle
            if middle.is_real_node():
                middle.parent = x
            update(x, update_size=(not self.is_lazy or not is_on_left_spine(x)))
            update(y, update_size=(not self.is_lazy or not is_on_left_spine(y)))
            return y

        def right_rotate(x: AVLNode):
            y, middle, parent = x.left, x.left.right, x.parent
            y.parent = parent
            if parent is None:
                self.root = y
            elif x is parent.left:
                parent.left = y
            else:
                parent.right = y
            y.right, x.parent, x.left = x, y, middle
            if middle.is_real_node():
                middle.parent = x
            update(x, update_size=(not self.is_lazy or not is_on_left_spine(x)))
            update(y, update_size=(not self.is_lazy or not is_on_left_spine(y)))
            return y

        rotations = upwards = size_updates = 0
        rebalance_done = False

        while node is not None:
            on_spine = self.is_lazy and is_on_left_spine(node)

            if rebalance_done:
                if on_spine:
                    # In a lazy tree, we do NOT maintain sizes on the left spine.
                    # Once rebalancing is done and we're on the left spine, stop.
                    break
                left_size = node.left.size if node.left.is_real_node() else 0
                right_size = node.right.size if node.right.is_real_node() else 0
                node.size = left_size + right_size + 1
                size_updates += 1
                node = node.parent
                continue

            old_height = node.height
            update(node, update_size=not on_spine)
            left_height = node.left.height if node.left.is_real_node() else -1
            right_height = node.right.height if node.right.is_real_node() else -1
            balance = left_height - right_height

            if balance == 2:
                if node.left.left.height < node.left.right.height:
                    left_rotate(node.left)
                    rotations += 1
                node = right_rotate(node)
                rotations += 1
                rebalance_done = True
            elif balance == -2:
                if node.right.right.height < node.right.left.height:
                    right_rotate(node.right)
                    rotations += 1
                node = left_rotate(node)
                rotations += 1
                rebalance_done = True
            elif node.height > old_height:
                upwards += 1
            else:
                rebalance_done = True
                if not on_spine:
                    size_updates += 1

            node = node.parent

        return rotations, upwards, size_updates

    def delete(self, x: AVLNode):
        """Delete the given node by reference."""
        if x is None or not isinstance(x, AVLNode) or not x.is_real_node():
            return

        def is_on_left_spine(node: AVLNode) -> bool:
            curr = node
            while curr.parent is not None:
                if curr is not curr.parent.left:
                    return False
                curr = curr.parent
            return True

        def replace_child(parent: AVLNode | None, old: AVLNode, new: AVLNode):
            if parent is None:
                self.root = new if new.is_real_node() else None
            elif parent.left is old:
                parent.left = new
            else:
                parent.right = new
            if new.is_real_node():
                new.parent = parent

        def update(node: AVLNode):
            left_h = node.left.height if node.left.is_real_node() else -1
            right_h = node.right.height if node.right.is_real_node() else -1
            node.height = max(left_h, right_h) + 1
            if not self.is_lazy or not is_on_left_spine(node):
                left_s = node.left.size if node.left.is_real_node() else 0
                right_s = node.right.size if node.right.is_real_node() else 0
                node.size = left_s + right_s + 1

        def left_rotate(node: AVLNode) -> AVLNode:
            y = node.right
            middle = y.left
            parent = node.parent
            y.parent = parent
            if parent is None:
                self.root = y
            elif node is parent.left:
                parent.left = y
            else:
                parent.right = y
            y.left = node
            node.parent = y
            node.right = middle
            if middle.is_real_node():
                middle.parent = node
            update(node)
            update(y)
            return y

        def right_rotate(node: AVLNode) -> AVLNode:
            y = node.left
            middle = y.right
            parent = node.parent
            y.parent = parent
            if parent is None:
                self.root = y
            elif node is parent.left:
                parent.left = y
            else:
                parent.right = y
            y.right = node
            node.parent = y
            node.left = middle
            if middle.is_real_node():
                middle.parent = node
            update(node)
            update(y)
            return y

        # Verify x belongs to this tree
        curr = x
        while curr.parent is not None:
            curr = curr.parent
        if curr is not self.root:
            return

        # Standard BST deletion
        if not x.left.is_real_node() or not x.right.is_real_node():
            child = x.left if x.left.is_real_node() else x.right
            rebalance_start = x.parent
            replace_child(x.parent, x, child)
        else:
            successor = x.right
            while successor.left.is_real_node():
                successor = successor.left
            if successor.parent is x:
                replace_child(x.parent, x, successor)
                successor.left = x.left
                successor.left.parent = successor
                rebalance_start = successor
            else:
                rebalance_start = successor.parent
                replace_child(successor.parent, successor, successor.right)
                successor.right = x.right
                successor.right.parent = successor
                replace_child(x.parent, x, successor)
                successor.left = x.left
                successor.left.parent = successor

        # Disconnect deleted node cleanly
        x.left = x.right = self.virtual
        x.parent = None
        x.height = 0
        x.size = 1

        # Rebalance up to the root
        node = rebalance_start
        while node is not None:
            update(node)
            left_h = node.left.height if node.left.is_real_node() else -1
            right_h = node.right.height if node.right.is_real_node() else -1
            balance = left_h - right_h

            if balance == 2:
                left_left_h = node.left.left.height if node.left.left.is_real_node() else -1
                left_right_h = node.left.right.height if node.left.right.is_real_node() else -1
                if left_left_h < left_right_h:
                    left_rotate(node.left)
                node = right_rotate(node)
            elif balance == -2:
                right_right_h = node.right.right.height if node.right.right.is_real_node() else -1
                right_left_h = node.right.left.height if node.right.left.is_real_node() else -1
                if right_right_h < right_left_h:
                    right_rotate(node.right)
                node = left_rotate(node)

            node = node.parent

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
        """return the root of the tree"""
        return self.root

    def get_height(self) -> int:
        """Return the tree height, or -1 if empty."""
        if not self.root or not self.root.is_real_node():
            return -1
        return self.root.height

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
