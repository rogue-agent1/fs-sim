#!/usr/bin/env python3
"""fs_sim: In-memory filesystem simulation with inodes."""
import sys, time

class Inode:
    def __init__(self, is_dir=False):
        self.is_dir = is_dir
        self.data = b"" if not is_dir else None
        self.children = {} if is_dir else None
        self.size = 0
        self.created = time.time()
        self.modified = time.time()

class FileSystem:
    def __init__(self):
        self.root = Inode(is_dir=True)

    def _resolve(self, path):
        parts = [p for p in path.split("/") if p]
        node = self.root
        for part in parts:
            if not node.is_dir or part not in node.children:
                return None
            node = node.children[part]
        return node

    def _resolve_parent(self, path):
        parts = [p for p in path.split("/") if p]
        if not parts: return None, None
        parent = self._resolve("/".join([""] + parts[:-1]) or "/")
        return parent, parts[-1]

    def mkdir(self, path):
        parent, name = self._resolve_parent(path)
        if parent is None or not parent.is_dir: raise FileNotFoundError(f"Parent not found: {path}")
        if name in parent.children: raise FileExistsError(f"Already exists: {path}")
        parent.children[name] = Inode(is_dir=True)

    def create(self, path, data=b""):
        parent, name = self._resolve_parent(path)
        if parent is None or not parent.is_dir: raise FileNotFoundError(f"Parent not found: {path}")
        if name in parent.children: raise FileExistsError(f"Already exists: {path}")
        node = Inode(is_dir=False)
        node.data = data
        node.size = len(data)
        parent.children[name] = node

    def read(self, path):
        node = self._resolve(path)
        if node is None: raise FileNotFoundError(path)
        if node.is_dir: raise IsADirectoryError(path)
        return node.data

    def write(self, path, data):
        node = self._resolve(path)
        if node is None: raise FileNotFoundError(path)
        if node.is_dir: raise IsADirectoryError(path)
        node.data = data
        node.size = len(data)
        node.modified = time.time()

    def ls(self, path="/"):
        node = self._resolve(path)
        if node is None: raise FileNotFoundError(path)
        if not node.is_dir: return [path.split("/")[-1]]
        return sorted(node.children.keys())

    def rm(self, path):
        parent, name = self._resolve_parent(path)
        if parent is None or name not in parent.children:
            raise FileNotFoundError(path)
        del parent.children[name]

    def exists(self, path):
        return self._resolve(path) is not None

def test():
    fs = FileSystem()
    fs.mkdir("/docs")
    fs.create("/docs/readme.txt", b"Hello World")
    assert fs.read("/docs/readme.txt") == b"Hello World"
    assert fs.ls("/") == ["docs"]
    assert fs.ls("/docs") == ["readme.txt"]
    # Write
    fs.write("/docs/readme.txt", b"Updated")
    assert fs.read("/docs/readme.txt") == b"Updated"
    # Delete
    fs.rm("/docs/readme.txt")
    assert fs.ls("/docs") == []
    # Exists
    assert fs.exists("/docs")
    assert not fs.exists("/docs/readme.txt")
    # Errors
    try: fs.read("/nope"); assert False
    except FileNotFoundError: pass
    try: fs.create("/docs", b""); assert False
    except FileExistsError: pass
    # Nested
    fs.mkdir("/docs/sub")
    fs.create("/docs/sub/file.txt", b"nested")
    assert fs.read("/docs/sub/file.txt") == b"nested"
    print("All tests passed!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test": test()
    else: print("Usage: fs_sim.py test")
