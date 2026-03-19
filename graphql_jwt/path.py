__all__ = ["PathDict"]


def filter_strings(items):
    return tuple(item for item in items if isinstance(item, str))


class PathDict(dict):

    def __repr__(self):
        """TODO: Implement this function"""
        return f"PathDict({dict.__repr__(self)})"

    def insert(self, path, value):
        """TODO: Implement this function"""
        dict.__setitem__(self, path, value)

    def parent(self, path):
        """TODO: Implement this function"""
        if not path:
            return ''
        parts = path.rsplit('/', 1)
        if len(parts) == 1:
            return ''
        return parts[0]
