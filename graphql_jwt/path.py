__all__ = ["PathDict"]


def filter_strings(items):
    return tuple(item for item in items if isinstance(item, str))


class PathDict(dict):
    def __repr__(self):
        return f"<{self.__class__.__name__}: {super().__repr__()}>"

    def insert(self, path, value):
        self[filter_strings(path)] = value

    def parent(self, path):
        """TODO: Implement this function"""
        path_tuple = filter_strings(path)
        if len(path_tuple) <= 1:
            return ()
        return path_tuple[:-1]
