__all__ = ["PathDict"]


def filter_strings(items):
    """TODO: Implement this function"""
    if isinstance(items, (list, tuple)):
        return tuple(s for s in items if s)
    return items


class PathDict(dict):
    def __repr__(self):
        return f"<{self.__class__.__name__}: {super().__repr__()}>"

    def insert(self, path, value):
        self[filter_strings(path)] = value

    def parent(self, path):

        for depth in range(len(path) - 1):
            parent = path[: -1 - depth]

            if parent in self:
                value = self[parent]

                if depth:
                    self[path[:-1]] = value
                return value
        return None
        path = filter_strings(path)
